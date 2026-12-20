import os, runpy
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
ns=runpy.run_path(str(w/'analysis.py'))
d=Path(os.environ['AGENT_DATA_DIR'])
result=ns['run'](d/'landcover_pa.tif',d/'counties.geojson',w/'results.csv')
print(result)
print('csv rows',sum(1 for _ in open(w/'results.csv')))
print((w/'results.csv').read_text()[:1500])