import os, geopandas as gpd, pandas as pd, numpy as np
b=os.environ['AGENT_DATA_DIR']; rr=gpd.read_file(os.path.join(b,'roads_az.gpkg'),layer='roads'); print('crs',rr.crs,'features',len(rr),'state codes',rr.state_code.value_counts(dropna=False).to_dict(),'null county',rr.county_geoid.isna().sum(),'county ids',rr.county_geoid.nunique())
incl={'S1100','S1200','S1400','S1500','S1630','S1640','S1730','S1740','S1750','S1780'}
rr=rr[rr.MTFCC.isin(incl)].copy(); geod=gpd.GeoSeries(rr.geometry,crs=rr.crs); gm=geod.length # degrees no use
pm=geod.to_crs('EPSG:5070').length.sum()/1609.344
# Compare with exact output summed geodesic length, area checks via supplied area and projected geom area
out=pd.read_csv(os.path.join(os.environ['AGENT_WORKSPACE'],'map_data.csv'))
print('projected miles',pm,'geod miles',out.mapped_road_miles.sum(),'pct diff',(pm/out.mapped_road_miles.sum()-1)*100)
c=gpd.read_file(os.path.join(b,'counties.geojson')); az=c[c.STATEFP.astype(str).str.zfill(2)=='04'].to_crs('EPSG:5070'); geomarea=az.geometry.area/2589988.110336; ar=az[['GEOID','CENSUSAREA']].copy(); ar['proj']=geomarea.values; ar['pctdiff']=(ar['proj']/ar.CENSUSAREA-1)*100; print('county land CENSUSAREA vs projected geom area pct diff range',ar.pctdiff.min(),ar.pctdiff.max(), 'median',ar.pctdiff.median())