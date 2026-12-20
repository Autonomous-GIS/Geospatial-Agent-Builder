import os, shutil, importlib.util
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE'])
print('browser executables:',{x:shutil.which(x) for x in ['node','chromium','chromium-browser','google-chrome','firefox']})
print('browser modules:',{x:bool(importlib.util.find_spec(x)) for x in ['playwright','selenium','bs4','esprima']})
print('workspace outputs:')
for f in sorted(W.iterdir()):
 if f.is_file() and not f.name.startswith('_'):
  print(f.name, f.stat().st_size)
