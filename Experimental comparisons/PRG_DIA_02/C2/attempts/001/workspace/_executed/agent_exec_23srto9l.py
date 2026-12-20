import os,json
from pathlib import Path
s=json.load(open(Path(os.environ['AGENT_WORKSPACE'])/'king_elevation_summary.json'))
print(json.dumps({'stats':s['statistics'],'validation':s['validation'],'geo':s['geographic_validity'],'raster':s['raster']},indent=2))