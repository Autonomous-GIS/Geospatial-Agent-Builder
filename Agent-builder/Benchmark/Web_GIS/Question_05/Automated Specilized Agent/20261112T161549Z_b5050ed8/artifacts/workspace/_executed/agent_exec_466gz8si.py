from pathlib import Path
p=Path(__import__('os').environ['AGENT_WORKSPACE'])/'index.html'
s=p.read_text()
s=s.replace("function geomBounds(f){return boundsCoords(f.geometry.coordinates)}", "function geomBounds(f){return boundsCoords(f.geometry.coordinates)}\nfunction collectionBounds(features){const b=[Infinity,Infinity,-Infinity,-Infinity];for(const f of features){const q=geomBounds(f);b[0]=Math.min(b[0],q[0]);b[1]=Math.min(b[1],q[1]);b[2]=Math.max(b[2],q[2]);b[3]=Math.max(b[3],q[3])}return b}")
s=s.replace("else if(zoom&&!code)fitBounds(geomBounds(app.parks[0]),35)","else if(zoom&&!code)fitBounds(collectionBounds(app.parks),35)")
s=s.replace("fitBounds(geomBounds(app.parks[0]),35);window.dispatchEvent", "fitBounds(collectionBounds(app.parks),35);window.dispatchEvent")
s=s.replace("else fitBounds(geomBounds(app.parks[0]),35)","else fitBounds(collectionBounds(app.parks),35)")
p.write_text(s)
print('full extent references',s.count('geomBounds(app.parks[0])'),'helper', 'collectionBounds(features)' in s)
