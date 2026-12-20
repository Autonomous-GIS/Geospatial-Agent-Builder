import os,zipfile,py_compile
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); out=ws/'brooklyn_school_map'
py_compile.compile(str(out/'server.py'),doraise=True)
zip_path=ws/'brooklyn_school_map.zip'
with zipfile.ZipFile(zip_path,'w',zipfile.ZIP_DEFLATED) as z:
 for p in out.rglob('*'):
  if p.is_file() and '__pycache__' not in p.parts: z.write(p,p.relative_to(ws))
print('zip',zip_path,'bytes',zip_path.stat().st_size)
print('files',[(str(p.relative_to(out)),p.stat().st_size) for p in out.rglob('*') if p.is_file() and '__pycache__' not in p.parts])