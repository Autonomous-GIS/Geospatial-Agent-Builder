import os, pandas as pd, geopandas as gpd, numpy as np
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); a=pd.read_csv(D/'acs_fl.csv',dtype='string'); g=gpd.read_file(D/'tracts_fl.gpkg')
print('income missing source repr',a.loc[a.median_household_income_usd_est.isna(),'GEOID'].head(20).tolist())
print('pop zero/income null overlap',int(((pd.to_numeric(a.total_population_est)==0)&a.median_household_income_usd_est.isna()).sum()))
print('income strings examples',a.median_household_income_usd_est.value_counts(dropna=False).head(12).to_dict())
# geometry checks
print('missing geom',int(g.geometry.isna().sum()),'empty',int(g.geometry.is_empty.sum()),'valid',int(g.geometry.is_valid.sum()),'invalid',int((~g.geometry.is_valid).sum()))
print('bounds',g.total_bounds)
print('areas',g.geometry.area.describe().to_dict())
# compare shapefile INTPT point distance to within polygon/project CRS
pt=gpd.GeoSeries(gpd.points_from_xy(pd.to_numeric(g.INTPTLON),pd.to_numeric(g.INTPTLAT)),crs='EPSG:4326')
gp=g.to_crs('EPSG:5070'); pp=pt.to_crs('EPSG:5070')
d=gp.geometry.representative_point().distance(pp)
contains=gp.geometry.covers(pp)
print('intpt outside geom',int((~contains).sum()),'rep point vs INTPT distance m quantiles',d.quantile([.5,.9,.99,1]).to_dict())
print('outside examples',g.loc[~contains,['GEOID','INTPTLAT','INTPTLON']].head(10).to_dict('records'))
print('largest mismatch',g.assign(d=d.values).nlargest(10,'d')[['GEOID','INTPTLAT','INTPTLON','d']].to_dict('records'))
print('points all in approximate florida bounds?',int(((pd.to_numeric(g.INTPTLAT)<24)|(pd.to_numeric(g.INTPTLAT)>32)|(pd.to_numeric(g.INTPTLON)<-88)|(pd.to_numeric(g.INTPTLON)>-79)).sum()))
