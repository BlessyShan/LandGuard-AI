from pathlib import Path
import cv2, numpy as np

def detect_change(reference_path:Path,current_path:Path,reports_dir:Path):
    ref=cv2.imread(str(reference_path)); cur=cv2.imread(str(current_path))
    if ref is None or cur is None:
        return {"ok":False,"status":"IMAGE_NOT_FOUND","message":"Put reference.jpg and current.jpg in data/","confidence":0,"changed_percent":0}
    cur=cv2.resize(cur,(ref.shape[1],ref.shape[0]))
    a=cv2.cvtColor(ref,cv2.COLOR_BGR2GRAY); b=cv2.cvtColor(cur,cv2.COLOR_BGR2GRAY)
    diff=cv2.GaussianBlur(cv2.absdiff(a,b),(5,5),0)
    _,mask=cv2.threshold(diff,35,255,cv2.THRESH_BINARY)
    k=np.ones((5,5),np.uint8); mask=cv2.morphologyEx(mask,cv2.MORPH_OPEN,k); mask=cv2.dilate(mask,k,1)
    changed=float(np.count_nonzero(mask))/mask.size*100
    contours,_=cv2.findContours(mask,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    boxes=[]
    for c in contours:
        ar=cv2.contourArea(c)
        if ar>=100:
            x,y,w,h=cv2.boundingRect(c); boxes.append({"x":x,"y":y,"width":w,"height":h,"area_px":round(ar,1)})
    overlay=cur.copy()
    for b in boxes: cv2.rectangle(overlay,(b["x"],b["y"]),(b["x"]+b["width"],b["y"]+b["height"]),(0,0,255),3)
    out=reports_dir/"change_result.jpg"; cv2.imwrite(str(out),overlay)
    flag=changed>1 or bool(boxes)
    conf=min(98,max(55,55+changed*4+min(len(boxes),5)*5))
    return {"ok":True,"status":"POSSIBLE_BOUNDARY_SHIFT" if flag else "NO_SIGNIFICANT_CHANGE",
      "message":"Visual differences found; human verification required." if flag else "No significant visual difference detected.",
      "confidence":round(conf,1),"changed_percent":round(changed,2),
      "regions":boxes[:10],"result_image":"/reports/change_result.jpg",
      "method":"OpenCV image-difference baseline",
      "legal_note":"Anomaly flag only; not a legal ownership decision."}
