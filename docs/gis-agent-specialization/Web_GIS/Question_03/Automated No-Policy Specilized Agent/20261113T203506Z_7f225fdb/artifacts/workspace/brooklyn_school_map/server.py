#!/usr/bin/env python3
"""Read-only local HTTP service and map for supplied Brooklyn GeoJSON."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
import argparse, json, os
BASE=Path(__file__).resolve().parent
class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kwargs): super().__init__(*args,directory=str(BASE),**kwargs)
    def do_GET(self):
        routes={'/api/neighborhoods':'/data/neighborhoods.geojson','/api/neighborhoods.geojson':'/data/neighborhoods.geojson','/api/schools':'/data/schools.geojson','/api/schools.geojson':'/data/schools.geojson','/api/coverage':'/data/coverage.json','/api/coverage.json':'/data/coverage.json'}
        if self.path.split('?',1)[0] in routes: self.path=routes[self.path.split('?',1)[0]]
        elif self.path.split('?',1)[0]=='/': self.path='/index.html'
        elif self.path.split('?',1)[0] not in ('/index.html','/data/neighborhoods.geojson','/data/schools.geojson','/data/coverage.json'):
            self.send_error(404,'Not found'); return
        return super().do_GET()
    def guess_type(self,path):
        if path.endswith('.geojson'): return 'application/geo+json'
        return super().guess_type(path)
    def do_POST(self): self.send_error(405,'Read-only service: POST is not supported')
    def do_PUT(self): self.send_error(405,'Read-only service: PUT is not supported')
    def do_PATCH(self): self.send_error(405,'Read-only service: PATCH is not supported')
    def do_DELETE(self): self.send_error(405,'Read-only service: DELETE is not supported')
    def log_message(self,fmt,*args): print('%s - %s'%(self.address_string(),fmt%args))
def main():
    ap=argparse.ArgumentParser(description='Serve a local read-only Brooklyn schools map and GeoJSON API')
    ap.add_argument('--host',default='127.0.0.1',help='bind address (default: loopback only)')
    ap.add_argument('--port',type=int,default=8000)
    args=ap.parse_args()
    print(f'Open http://{args.host}:{args.port}/ (read-only; Ctrl+C to stop)')
    ThreadingHTTPServer((args.host,args.port),Handler).serve_forever()
if __name__=='__main__': main()
