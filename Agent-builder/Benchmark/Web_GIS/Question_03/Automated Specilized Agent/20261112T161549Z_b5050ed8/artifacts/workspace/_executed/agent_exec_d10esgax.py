import os,pathlib,textwrap,json
W=pathlib.Path(os.environ['AGENT_WORKSPACE']); APP=W/'brooklyn-webgis'
server=r'''#!/usr/bin/env python3
"""Loopback-only, GET-only GeoJSON service and static map server."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from pathlib import Path
import json, os

ROOT = Path(__file__).resolve().parent
COLLECTIONS = {
    "neighborhoods": {"title": "Brooklyn neighborhoods (NTA 2020)", "file": ROOT / "data/neighborhoods.geojson", "geometry": "MultiPolygon", "count": 69, "bbox": [-74.0418964311, 40.5695299945, -73.8335592381, 40.7391279536], "fields": ["nta2020", "ntaname", "ntaabbrev", "ntatype", "cdta2020", "cdtaname", "boroname", "school_record_count"]},
    "schools": {"title": "Brooklyn public-school point records", "file": ROOT / "data/schools.geojson", "geometry": "Point", "count": 600, "bbox": [-74.0381030004, 40.5740289998, -73.86296099997, 40.7269700003], "fields": ["ATS", "Name", "Building_C", "Location_C", "Geographic", "Latitude", "Longitude"]},
}
def read_fc(key):
    with COLLECTIONS[key]["file"].open(encoding="utf-8") as f:
        return json.load(f)

def json_bytes(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode("utf-8")

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)
    def _send(self, status, body, content_type="application/json; charset=utf-8"):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        if self.command != "HEAD": self.wfile.write(body)
    def do_GET(self):
        u = urlparse(self.path)
        if u.path.startswith("/api"):
            return self.api(u.path, parse_qs(u.query, keep_blank_values=True))
        return super().do_GET()
    def do_HEAD(self):
        u = urlparse(self.path)
        if u.path.startswith("/api"):
            return self.api(u.path, parse_qs(u.query, keep_blank_values=True))
        return super().do_HEAD()
    def api(self, path, qs):
        if path in ("/api", "/api/"):
            result={"title":"Brooklyn local read-only GeoJSON service", "description":"GET-only API; GeoJSON positions are longitude, latitude in WGS 84 (RFC 7946 / CRS84 convention). Optional bbox uses west,south,east,north decimal degrees and intersects feature bounding boxes.", "collections":"/api/collections", "items":"/api/collections/{collectionId}/items", "methods":["GET","HEAD","OPTIONS"]}
        elif path == "/api/collections":
            result={"collections":[{"id":k,"title":v["title"],"itemType":"feature","geometryType":v["geometry"],"numberReturned":v["count"],"extent":{"spatial":{"bbox":[v["bbox"]],"crs":"OGC:CRS84"}},"fields":v["fields"],"items":f"/api/collections/{k}/items"} for k,v in COLLECTIONS.items()]}
        else:
            bits=path.strip("/").split("/")
            if len(bits) not in (4,5) or bits[:2] != ["api","collections"] or bits[2] not in COLLECTIONS or bits[3] != "items" or len(bits)==5:
                body=json_bytes({"error":"Not found","available":"/api/collections"}); return self._send(404,body)
            key=bits[2]; fc=read_fc(key)
            if "bbox" in qs:
                raw=qs["bbox"]
                try:
                    if len(raw)!=1: raise ValueError()
                    b=[float(v) for v in raw[0].split(",")]
                    if len(b)!=4 or not all(map(lambda x: x==x and abs(x)<1e100,b)): raise ValueError()
                    west,south,east,north=b
                    if not (-180<=west<east<=180 and -90<=south<north<=90): raise ValueError()
                except Exception:
                    body=json_bytes({"error":"bbox must be west,south,east,north with valid decimal-degree ranges; antimeridian-crossing boxes are not supported."}); return self._send(400,body)
                def bbox_hit(feature):
                    geom=feature["geometry"]
                    coords=geom["coordinates"]
                    if geom["type"] == "Point":
                        x,y=coords; return west<=x<=east and south<=y<=north
                    stack=list(coords); xs=[]; ys=[]
                    while stack:
                        v=stack.pop()
                        if isinstance(v,list) and v and isinstance(v[0],(int,float)):
                            xs.append(v[0]); ys.append(v[1])
                        elif isinstance(v,list): stack.extend(v)
                    return bool(xs) and max(xs)>=west and min(xs)<=east and max(ys)>=south and min(ys)<=north
                fc["features"]=[f for f in fc["features"] if bbox_hit(f)]
            result=fc
        body=json_bytes(result)
        ctype="application/geo+json; charset=utf-8" if path.endswith("/items") else "application/json; charset=utf-8"
        return self._send(200,body,ctype)
    def do_OPTIONS(self):
        self.send_response(204); self.send_header("Allow","GET, HEAD, OPTIONS"); self.send_header("Content-Length","0"); self.end_headers()
    def _readonly(self):
        body=json_bytes({"error":"Read-only service: only GET and HEAD are supported."})
        self.send_response(405); self.send_header("Allow","GET, HEAD, OPTIONS"); self.send_header("Content-Type","application/json; charset=utf-8"); self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)
    do_POST=do_PUT=do_PATCH=do_DELETE=_readonly

if __name__ == "__main__":
    host="127.0.0.1"; port=int(os.environ.get("PORT","8000"))
    print(f"Brooklyn Web GIS: http://{host}:{port}/  (Ctrl-C to stop)")
    ThreadingHTTPServer((host,port),Handler).serve_forever()
'''
(APP/'serve.py').write_text(server)
