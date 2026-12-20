"use strict";
const statusEl = document.getElementById("status");
const layersEl = document.getElementById("layers");
const legendEl = document.getElementById("legend");
const fieldEl = document.getElementById("field");
const searchEl = document.getElementById("find");
const colors = ["#0072B2", "#E69F00", "#009E73", "#CC79A7", "#D55E00", "#56B4E9", "#000000"];
const visible = new Map();
let map = null, datasets = [], timer = null;
function setStatus(msg) { statusEl.textContent = msg; }
function popupFor(properties) {
  const node = document.createElement("div");
  Object.entries(properties || {}).forEach(([key,value]) => {
    const div = document.createElement("div"); div.className="feature-row";
    const label = document.createElement("strong"); label.textContent=key+": ";
    const text=document.createElement("span"); text.textContent=String(value ?? "No data").slice(0,240);
    div.appendChild(label); div.appendChild(text); node.appendChild(div);
  });
  return node; // Never interpolate untrusted values into HTML.
}
async function refresh() {
  if (!map) return;
  let count=0, partial=false;
  for (const item of datasets) {
    const state = visible.get(item.id);
    if (state.layer) { map.removeLayer(state.layer); state.layer=null; }
    if (!state.checked) continue;
    const bb=map.getBounds();
    const bbox=[bb.getWest(),bb.getSouth(),bb.getEast(),bb.getNorth()];
    if (bbox[0] > bbox[2] || bbox[0] < -180 || bbox[2] > 180) continue;
    const qs=new URLSearchParams({bbox:bbox.map(v=>v.toFixed(7)).join(","),limit:String(Math.min(300,item.max_page_size))});
    const q=searchEl.value.trim(), field=fieldEl.value;
    if (q && item.fields.includes(field)) { qs.set("filter_field",field); qs.set("q",q); }
    try {
      const response=await fetch(`/api/collections/${encodeURIComponent(item.id)}/items?${qs}`);
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const geojson=await response.json(); count+=geojson.features.length;
      if (geojson.numberMatched>geojson.numberReturned) partial=true;
      const style={color:colors[item.index%colors.length],weight:1.8,fillOpacity:.38};
      const layer=L.geoJSON(geojson, {style:()=>style,
        pointToLayer:(feature,latlng)=>L.circleMarker(latlng,{radius:6,...style}),
        onEachFeature:(feature,layer)=>layer.bindPopup(()=>popupFor(feature.properties))});
      layer.addTo(map);state.layer=layer;
    } catch (err) { console.error(err);setStatus(`Layer failed: ${item.title}`); }
  }
  if (count>=0) setStatus(`${count} visible features${partial ? " (page limit; zoom in for more)" : ""}`);
}
function scheduleRefresh(){if(timer)clearTimeout(timer);timer=setTimeout(refresh,260);}
async function init(){
  if(typeof L==="undefined"){setStatus("Map library not loaded; connect to the internet for Leaflet.");return;}
  const response=await fetch("/api/collections");if(!response.ok)throw new Error("Failed to load collections");
  const payload=await response.json();datasets=payload.collections.map((c,i)=>({...c,index:i}));
  map=L.map("map",{worldCopyJump:false}).setView([0,0],2);
  document.querySelector(".fallback")?.remove();
  if(payload.basemap==="osm")L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png",{attribution:"© OpenStreetMap contributors",maxZoom:19}).addTo(map);
  const boxes=[];
  for(const item of datasets){
    const row=document.createElement("div");row.className="layer";
    const label=document.createElement("label");
    const check=document.createElement("input");check.type="checkbox";check.checked=true;
    check.addEventListener("change",()=>{visible.get(item.id).checked=check.checked; scheduleRefresh();});
    const span=document.createElement("span");span.textContent=item.title;
    label.appendChild(check);label.appendChild(span);row.appendChild(label);layersEl.appendChild(row);
    visible.set(item.id,{checked:true,layer:null});
    const swatch=document.createElement("div");
    const square=document.createElement("span");square.className="swatch";square.style.background=colors[item.index%colors.length];
    const text=document.createElement("span");text.textContent=item.title;
    swatch.appendChild(square);swatch.appendChild(text);legendEl.appendChild(swatch);
    item.fields.forEach(f=>{if(![...fieldEl.options].some(o=>o.value===f)){const opt=new Option(f,f);fieldEl.add(opt);}});
    if(Array.isArray(item.bbox)&&item.bbox.length===4) boxes.push(item.bbox);
  }
  if(boxes.length){const b=[Math.min(...boxes.map(x=>x[1])),Math.min(...boxes.map(x=>x[0])),Math.max(...boxes.map(x=>x[3])),Math.max(...boxes.map(x=>x[2]))];map.fitBounds([[b[0],b[1]],[b[2],b[3]]],{maxZoom:13,padding:[20,20]});}
  document.getElementById("apply").addEventListener("click",refresh);
  document.getElementById("clear").addEventListener("click",()=>{searchEl.value="";refresh();});
  map.on("moveend",scheduleRefresh); await refresh();
}
init().catch(err=>{console.error(err);setStatus(`Unable to initialize local map: ${err.message}`);});
