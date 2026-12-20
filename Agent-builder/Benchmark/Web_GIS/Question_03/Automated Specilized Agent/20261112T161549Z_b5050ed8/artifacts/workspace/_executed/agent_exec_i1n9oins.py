import os,pathlib,zipfile
W=pathlib.Path(os.environ['AGENT_WORKSPACE']);A=W/'brooklyn-webgis';p=A/'index.html';s=p.read_text()
old='setView({...drag.v,x:drag.v.x-dx,y:drag.v.y+dy})'
new='setView({...drag.v,x:drag.v.x-dx,y:drag.v.y-dy})'
assert old in s
p.write_text(s.replace(old,new))
z=W/'brooklyn-webgis.zip'
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as f:
 for q in A.rglob('*'):
  if q.is_file():f.write(q,pathlib.Path('brooklyn-webgis')/q.relative_to(A))
print('fixed vertical pan direction; repackaged',z.stat().st_size)
