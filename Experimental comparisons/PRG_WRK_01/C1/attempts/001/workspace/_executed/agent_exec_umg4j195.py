import os, pathlib, subprocess, sys, pandas as pd, geopandas as gpd
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
p=subprocess.run([sys.executable,'-m','pytest','-q','test_poverty_pipeline.py'],cwd=ws,text=True,capture_output=True)
print('pytest',p.returncode,p.stdout,p.stderr[-2000:])
csv=pd.read_csv(ws/'fl_county_poverty.csv',dtype={'GEOID':str}); geo=gpd.read_file(ws/'fl_county_poverty.gpkg',layer='county_poverty')
print('csv',csv.shape, list(csv.columns),'unique',csv.GEOID.nunique(),'rate range',csv.poverty_rate_pct.min(),csv.poverty_rate_pct.max())
print('gpkg',geo.shape,geo.crs,geo.GEOID.nunique(),'invalid',(~geo.geometry.is_valid).sum(),'null rate',geo.poverty_rate_pct.isna().sum())
print('county coverage',csv.GEOID.min(),csv.GEOID.max(), 'totals',csv[['poverty_universe_estimate','below_poverty_estimate']].sum().to_dict())
