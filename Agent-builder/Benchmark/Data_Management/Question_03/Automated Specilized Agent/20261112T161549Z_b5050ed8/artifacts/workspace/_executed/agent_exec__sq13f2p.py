import os,stat,pyproj
from pathlib import Path
p=Path(pyproj.datadir.get_data_dir())/'proj.db'
print(p,p.exists(),p.stat().st_size,oct(p.stat().st_mode),os.access(p,os.R_OK),pyproj.proj_version_str)
