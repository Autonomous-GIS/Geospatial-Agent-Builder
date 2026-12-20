import os,geopandas as gpd,pandas as pd,numpy as np
from shapely.geometry import Point
D=os.environ['AGENT_DATA_DIR']; g=gpd.read_file(D+'/tracts_pa.gpkg'); a=pd.read_csv(D+'/acs_pa.csv',dtype={'GEOID':'string','state':'string','county':'string','tract':'string'})
# internal point coverage
pts=[Point(float(x),float(y)) for x,y in zip(g.INTPTLON,g.INTPTLAT)]
print('intpt numeric missing',pd.to_numeric(g.INTPTLAT,errors='coerce').isna().sum(),pd.to_numeric(g.INTPTLON,errors='coerce').isna().sum())
print('internal point covered',sum(geom.covers(pt) for geom,pt in zip(g.geometry,pts)),len(g))
print('name examples',a.NAME.iloc[-5:].tolist())
for c in ['total_population_est','poverty_universe_est','below_poverty_est','median_household_income_usd_est']:
 x=a[c].dropna().to_numpy(); print(c,'minmax',x.min(),x.max(),'noninteger',int((np.abs(x-np.round(x))>1e-8).sum()))
print('geo field dtypes',g.dtypes.astype(str).to_dict())
# name tract label compare basic exact expected tract formatting
print('state geoid parts consistency',sum((a.state+a.county+a.tract)==a.GEOID))