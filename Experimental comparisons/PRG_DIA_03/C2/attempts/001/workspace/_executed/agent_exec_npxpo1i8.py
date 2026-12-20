import os, runpy
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
ns=runpy.run_path(str(w/'analysis.py'))
r=ns['run'](d/'landcover_pa.tif',d/'counties.geojson',w/'results.csv')
print(r)
print('CSV lines',sum(1 for _ in open(w/'results.csv')))
print((w/'results.csv').read_text()[:1800])