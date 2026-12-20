import os,json,collections,hashlib,csv,re,zipfile
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']);W=Path(os.environ['AGENT_WORKSPACE'])
a=json.load(open(D/'web_service_features.geojson'));b=json.load(open(D/'web_map_features.geojson'));cfg=json.load(open(D/'web_map_config.json'))
A=a['features'];B=b['features']
print('input metadata',a.keys(),b.keys(),'crs',a.get('crs'),b.get('crs'),'config',cfg)
for label,fs in [('service',A),('map',B)]:
 print(label,'n',len(fs),'feature types',collections.Counter(f.get('type') for f in fs),'geoms',collections.Counter((f.get('geometry') or {}).get('type') for f in fs),'prop schemas',collections.Counter(tuple(sorted((f.get('properties') or {}).keys())) for f in fs),'ats unique',len({f['properties'].get('ATS') for f in fs}),'webid unique',len({f['properties'].get('web_id') for f in fs}))
for f in ['reconciled_school_records.geojson','reconciliation_report.json','school_snapshot_crosswalk.csv','brooklyn_school_explorer.html','brooklyn_school_explorer_bundle.zip','README_reconciliation.txt']:
 p=W/f; print('artifact',f,'exists',p.exists(),'bytes',p.stat().st_size if p.exists() else None)
 if f.endswith('.zip'):
  z=zipfile.ZipFile(p); print(' zip entries',z.namelist())
