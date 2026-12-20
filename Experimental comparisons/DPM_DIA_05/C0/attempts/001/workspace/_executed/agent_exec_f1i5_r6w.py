import subprocess,os,geopandas as gpd,pandas as pd,fiona
p=subprocess.run(['python','analysis.py'],cwd=os.environ['AGENT_WORKSPACE'],capture_output=True,text=True,timeout=300)
print(p.returncode,p.stdout,p.stderr[:2000])
ws=os.environ['AGENT_WORKSPACE']; print('sizes',[(x,os.path.getsize(ws+'/'+x)) for x in ['roads_reviewed.gpkg','audit.csv','analysis.py']])
a=pd.read_csv(ws+'/audit.csv');print(a[a.metric.str.contains('duplicate|valid|empty|inventory_gross|king_coded_records_no')][['metric','value']].to_string(index=False))
with fiona.open(ws+'/roads_reviewed.gpkg',layer='roads_reviewed') as f: print('layer',len(f),f.crs,f.schema['geometry'],len(f.schema['properties']),f.bounds)
