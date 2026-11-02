let map,field,ref,markers=[];function show(id){document.querySelectorAll(".screen").forEach(x=>x.classList.remove("active"));document.getElementById(id).classList.add("active");document.querySelectorAll("nav button").forEach(x=>x.classList.remove("active"));[...document.querySelectorAll("nav button")].find(x=>x.textContent.toLowerCase().includes(id==="map"?"survey map":id==="details"?"survey details":"change detection"))?.classList.add("active");if(id==="map")setTimeout(()=>map.invalidateSize(),50)}
async function refresh(){let s=await fetch("/api/state").then(r=>r.json());document.getElementById("count").textContent=s.points.length+" boundary points";document.getElementById("area").textContent=s.stats.area_acres.toFixed(2)+" Acre";document.getElementById("perimeter").textContent=s.stats.perimeter_m.toFixed(2)+" m";document.getElementById("accuracy").textContent=s.avg_accuracy_m?s.avg_accuracy_m.toFixed(3)+" m":"—";document.getElementById("status").textContent=s.points.length>=3?"Surveyed":"Waiting";document.getElementById("pid").textContent=s.parcel_id;document.getElementById("owner").textContent=s.owner_name;document.getElementById("village").textContent=s.village;document.getElementById("date").textContent=s.survey_date;document.getElementById("total").textContent=s.points.length;document.getElementById("avg").textContent=s.avg_accuracy_m?s.avg_accuracy_m.toFixed(3)+" m":"—";document.getElementById("dstatus").textContent=s.points.length>=3?"Verified (demo)":"Pending";document.getElementById("points").innerHTML=s.points.map(p=>`<div class="point"><div><b>${p.id}</b><br><small>${p.lat.toFixed(6)}, ${p.lng.toFixed(6)}</small></div><small>${p.accuracy_m?p.accuracy_m.toFixed(2)+" m":"GNSS"}</small></div>`).join("");if(field)map.removeLayer(field);if(ref)map.removeLayer(ref);markers.forEach(x=>map.removeLayer(x));markers=[];let r=await fetch("/api/reference").then(x=>x.json());ref=L.geoJSON(r,{style:{color:"#777",weight:2,dashArray:"6 5",fillOpacity:.03}}).addTo(map);if(s.geojson)field=L.geoJSON(s.geojson,{style:{color:"#2f8f3a",weight:4,fillOpacity:.16}}).addTo(map);s.points.forEach(p=>markers.push(L.marker([p.lat,p.lng]).addTo(map).bindPopup(`<b>${p.id}</b><br>${p.lat.toFixed(6)}, ${p.lng.toFixed(6)}`)));if(s.points.length)map.fitBounds(L.latLngBounds(s.points.map(p=>[p.lat,p.lng])).pad(.35))}
async function demo(){await fetch("/api/demo",{method:"POST"});await refresh();show("map")}async function resetSurvey(){await fetch("/api/reset",{method:"POST"});await refresh()}function phonePoint(){if(!navigator.geolocation)return alert("Use Load Demo Survey.");navigator.geolocation.getCurrentPosition(async p=>{await fetch("/api/capture",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({lat:p.coords.latitude,lng:p.coords.longitude,accuracy_m:p.coords.accuracy,source:"PHONE-GNSS"})});await refresh()},()=>alert("Location permission denied."),{enableHighAccuracy:true})}
async function runAI(){let d=await fetch("/api/change-detection",{method:"POST"}).then(r=>r.json());document.getElementById("cstatus").textContent=d.status||"Analysis";document.getElementById("cmsg").textContent=d.message||"";document.getElementById("conf").textContent=d.confidence?d.confidence+"%":"—";document.getElementById("changed").textContent=d.changed_percent+"%"}async function report(){let d=await fetch("/api/report").then(r=>r.json());document.getElementById("report").innerHTML=`<b>Report ID:</b> ${d.report_id}<br><a href="${d.download}" target="_blank">Open verification report</a>`}
document.addEventListener("DOMContentLoaded",()=>{
  map=L.map("mapbox",{zoomControl:true}).setView([10.00004,78.27004],17);

  const street=L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",{
    maxZoom:20,
    attribution:"&copy; OpenStreetMap contributors"
  });

  const satellite=L.tileLayer("https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",{
    maxZoom:19,
    attribution:"Tiles &copy; Esri"
  });

  street.addTo(map);

  L.control.layers({
    "Street Map":street,
    "Satellite Imagery":satellite
  },null,{collapsed:false,position:"topright"}).addTo(map);

  L.control.scale({imperial:false,position:"bottomleft"}).addTo(map);

  if(L.control.locate){
    L.control.locate({
      position:"topleft",
      strings:{title:"Locate me"},
      flyTo:true,
      keepCurrentZoomLevel:false,
      showPopup:false,
      locateOptions:{enableHighAccuracy:true}
    }).addTo(map);
  }

  refresh();
})