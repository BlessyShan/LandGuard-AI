import requests,time
URL="http://127.0.0.1:5000/api/capture"
requests.post("http://127.0.0.1:5000/api/reset")
points=[
 {"lat":10.000010,"lng":78.270010,"accuracy_m":2.8,"satellites":9},
 {"lat":10.000012,"lng":78.270078,"accuracy_m":2.5,"satellites":10},
 {"lat":10.000078,"lng":78.270082,"accuracy_m":3.1,"satellites":9},
 {"lat":10.000080,"lng":78.270008,"accuracy_m":2.6,"satellites":10}]
for i,p in enumerate(points,1):
    p["source"]="SIMULATOR"
    r=requests.post(URL,json=p,timeout=5)
    print("P",i,r.status_code,r.json()); time.sleep(1)
print("Done. Refresh the dashboard.")
