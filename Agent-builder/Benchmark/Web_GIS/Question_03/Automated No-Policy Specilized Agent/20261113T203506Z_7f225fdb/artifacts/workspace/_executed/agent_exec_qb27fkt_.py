from pathlib import Path
import os,zipfile,json
ws=Path(os.environ['AGENT_WORKSPACE']); out=ws/'brooklyn_school_map'; p=out/'index.html'; t=p.read_text(); old="${Math.abs(b[0]).toFixed(4)}°–${Math.abs(b[2]).toFixed(4)}° W"; new="${Math.abs(b[2]).toFixed(4)}°–${Math.abs(b[0]).toFixed(4)}° W"; assert old in t; p.write_text(t.replace(old,new))
state=out/'skill_task_state.json'; d=json.loads(state.read_text()); d['completed_operations'].append('Validated all 69 neighborhood polygons and 600 school points have valid geometries; verified supplied school longitude/latitude attributes align with point coordinates to <5e-10 degrees. Confirmed GeoJSON content types, archive contents, and corrected west-longitude extent ordering.'); state.write_text(json.dumps(d,indent=2))
zp=ws/'brooklyn_school_map.zip'
with zipfile.ZipFile(zp,'w',zipfile.ZIP_DEFLATED) as z:
 for f in out.rglob('*'):
  if f.is_file() and '__pycache__' not in f.parts: z.write(f,f.relative_to(ws))
print('archive refreshed',zp.stat().st_size,'extent display corrected')