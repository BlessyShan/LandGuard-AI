from flask import Flask, jsonify, request, render_template, send_from_directory
from flask_cors import CORS
from pathlib import Path
from datetime import datetime
from math import radians, sin, cos, sqrt, atan2
from shapely.geometry import Polygon
from ai.change_detection import detect_change
import json, uuid

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"; REPORTS = BASE / "reports"
DATA.mkdir(exist_ok=True); REPORTS.mkdir(exist_ok=True)

app = Flask(__name__)
CORS(app)

state = {
    "parcel_id": "LG-DEMO-001",
    "owner_name": "Ramesh Kumar",
    "village": "Demo Village",
    "survey_date": datetime.now().strftime("%d-%m-%Y"),
    "points": [],
    "change_result": None,
    "reference_polygon": [
        [78.270000,10.000000],[78.270090,10.000000],
        [78.270090,10.000090],[78.270000,10.000090],
        [78.270000,10.000000]
    ]
}

def local_xy(points):
    lat0=sum(p["lat"] for p in points)/len(points)
    lon0=sum(p["lng"] for p in points)/len(points)
    R=6371000
    return [(radians(p["lng"]-lon0)*R*cos(radians(lat0)),
             radians(p["lat"]-lat0)*R) for p in points]

def stats(points):
    if len(points)<3:
        return {"area_m2":0,"area_acres":0,"perimeter_m":0}
    poly=Polygon(local_xy(points))
    return {"area_m2":round(abs(poly.area),2),
            "area_acres":round(abs(poly.area)/4046.8564224,2),
            "perimeter_m":round(poly.length,2)}

def geojson():
    if len(state["points"])<3: return None
    c=[[p["lng"],p["lat"]] for p in state["points"]]; c.append(c[0])
    return {"type":"Feature","properties":{"parcel_id":state["parcel_id"]},
            "geometry":{"type":"Polygon","coordinates":[c]}}

@app.get("/")
def home(): return render_template("index.html")

@app.get("/api/state")
def api_state():
    vals=[p["accuracy_m"] for p in state["points"] if p.get("accuracy_m") is not None and p["accuracy_m"]>0]
    return jsonify({**state,"stats":stats(state["points"]),
        "avg_accuracy_m":round(sum(vals)/len(vals),3) if vals else None,
        "geojson":geojson()})

@app.post("/api/reset")
def reset():
    state["points"]=[]; state["change_result"]=None
    state["survey_date"]=datetime.now().strftime("%d-%m-%Y")
    return jsonify(ok=True)

@app.post("/api/capture")
def capture():
    d=request.get_json(silent=True) or {}
    try: lat=float(d["lat"]); lng=float(d["lng"])
    except (KeyError,TypeError,ValueError):
        return jsonify(ok=False,error="lat and lng are required"),400
    p={"id":f"P{len(state['points'])+1}","lat":lat,"lng":lng,
       "alt":float(d.get("alt",0)),"accuracy_m":float(d.get("accuracy_m",0) or 0),
       "satellites":int(d.get("satellites",0) or 0),
       "laser_mm":float(d.get("laser_mm",0) or 0),
       "source":d.get("source","GNSS"),
       "timestamp":datetime.now().isoformat(timespec="seconds")}
    state["points"].append(p)
    return jsonify(ok=True,point=p,count=len(state["points"]),stats=stats(state["points"]))

@app.post("/api/demo")
def demo():
    pts=[(10.000010,78.270010,2.8,9),(10.000012,78.270078,2.5,10),
         (10.000078,78.270082,3.1,9),(10.000080,78.270008,2.6,10)]
    state["points"]=[]
    for lat,lng,acc,sat in pts:
        state["points"].append({"id":f"P{len(state['points'])+1}","lat":lat,"lng":lng,
            "alt":0,"accuracy_m":acc,"satellites":sat,"laser_mm":0,
            "source":"SIMULATOR","timestamp":datetime.now().isoformat(timespec="seconds")})
    return jsonify(ok=True,points=state["points"],stats=stats(state["points"]))

@app.post("/api/change-detection")
def change():
    result=detect_change(BASE/"data/reference.jpg",BASE/"data/current.jpg",REPORTS)
    state["change_result"]=result
    return jsonify(result)

@app.get("/api/reference")
def reference():
    return jsonify({"type":"Feature","properties":{"parcel_id":state["parcel_id"]},
      "geometry":{"type":"Polygon","coordinates":[state["reference_polygon"]]}})

@app.get("/api/report")
def report():
    rid=f"LG-{uuid.uuid4().hex[:8].upper()}"
    payload={"report_id":rid,"parcel_id":state["parcel_id"],
      "owner_name":state["owner_name"],"village":state["village"],
      "survey_date":state["survey_date"],"boundary_points":state["points"],
      "survey_stats":stats(state["points"]),"change_detection":state["change_result"],
      "disclaimer":"LANDGUARD AI flags discrepancies for human verification. It does not determine legal ownership."}
    path=REPORTS/f"{rid}.json"; path.write_text(json.dumps(payload,indent=2),encoding="utf-8")
    return jsonify(ok=True,report_id=rid,download=f"/reports/{path.name}")

@app.get("/reports/<path:name>")
def reports(name): return send_from_directory(REPORTS,name,as_attachment=True)

if __name__=="__main__":
    print("LANDGUARD AI: http://127.0.0.1:5000")
    app.run(host="0.0.0.0",port=5000,debug=True)
