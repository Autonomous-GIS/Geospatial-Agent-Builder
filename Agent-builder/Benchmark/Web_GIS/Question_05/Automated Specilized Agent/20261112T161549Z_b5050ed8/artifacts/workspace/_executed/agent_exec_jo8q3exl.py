from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'index.html';s=p.read_text();old='[app.parks,app.schools,app.ntas,app.parkMembers,app.schoolMembers,app.labels]=vals;';new='[app.parks,app.schools,app.ntas]=vals.slice(0,3).map(fc=>fc.features);[app.parkMembers,app.schoolMembers,app.labels]=vals.slice(3);';assert old in s;s=s.replace(old,new);p.write_text(s)
print('fixed GeoJSON FeatureCollection unpacking')