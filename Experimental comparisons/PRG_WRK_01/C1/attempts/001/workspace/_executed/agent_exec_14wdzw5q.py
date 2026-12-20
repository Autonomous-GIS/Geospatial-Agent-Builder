import os,pathlib,subprocess,sys,pandas as pd,geopandas as gpd
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
for cmd in [[sys.executable,'poverty_pipeline.py'],[sys.executable,'-m','pytest','-q','test_poverty_pipeline.py']]:
 r=subprocess.run(cmd,cwd=ws,text=True,capture_output=True); print(cmd[1:],r.returncode,r.stdout.strip(),r.stderr[-500:])
c=pd.read_csv(ws/'fl_county_poverty.csv',dtype={'GEOID':str}); g=gpd.read_file(ws/'fl_county_poverty.gpkg',layer='county_poverty')
print('CSV sample',c.head(1).to_dict('records')); print('rows',len(c),len(g),'ids match',set(c.GEOID)==set(g.GEOID),'geometry_valid',g.geometry.is_valid.all(),'crs',g.crs,'rate bounds',c.poverty_rate_pct.min(),c.poverty_rate_pct.max())
print('files',[(n,(ws/n).stat().st_size) for n in ['fl_county_poverty.csv','fl_county_poverty.gpkg','poverty_pipeline.py','test_poverty_pipeline.py']])