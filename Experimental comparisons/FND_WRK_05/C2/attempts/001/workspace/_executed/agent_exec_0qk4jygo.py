import geopandas as gpd, pandas as pd, numpy as np, os
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
target={'04013':'Maricopa','04021':'Pinal','04019':'Pima'}
co=gpd.read_file(D/'counties.geojson')
co['GEOID']=co.GEOID.astype(str).str.zfill(5)
co=co[co.GEOID.isin(target)].copy().to_crs('EPSG:5070')
co['county']=co.GEOID.map(target)
co['area_geom_km2']=co.geometry.area/1e6
co['land_area_km2']=co.CENSUSAREA*2.589988110336
print(co[['county','CENSUSAREA','land_area_km2','area_geom_km2']].to_string(index=False))
roads=gpd.read_file(D/'roads_az.gpkg').to_crs('EPSG:5070')
# use spatial index, then intersection per county
sidx=roads.sindex
roadvals={}
for _,c in co.iterrows():
 ids=sidx.query(c.geometry,predicate='intersects')
 sub=roads.iloc[ids]
 lengths=sub.geometry.intersection(c.geometry).length
 roadvals[c.county]={'km':lengths.sum()/1000,'intersecting_features':int((lengths>0).sum()),'candidate_features':len(ids)}
print('road',roadvals)
# Conservation check union intersection
union=co.geometry.union_all()
ids=sidx.query(union,predicate='intersects'); sub=roads.iloc[ids]
union_len=sub.geometry.intersection(union).length.sum()/1000
print('union km',union_len,'sum counties',sum(x['km'] for x in roadvals.values()),'difference',sum(x['km'] for x in roadvals.values())-union_len)
# Hospitals
h=pd.read_csv(D/'hospitals.csv')
h['county_fips5']=h.county_fips.astype(str).str.zfill(5)
hopen=h[(h.state=='AZ') & (h.status=='OPEN') & h.county_fips5.isin(target)].copy()
print('open by fips/county',hopen.groupby(['county_fips5','county']).size().to_dict())
print('bed missing',hopen.groupby('county_fips5').beds.agg(['count','size','sum']).to_dict('index'))
# point in polygon coordinate check
pts=gpd.GeoDataFrame(hopen,geometry=gpd.points_from_xy(hopen.longitude,hopen.latitude),crs='EPSG:4326').to_crs('EPSG:5070')
joined=gpd.sjoin(pts,co[['GEOID','county','geometry']],how='left',predicate='within')
print('spatial assigned matches',((joined.county==joined.GEOID.map(target)).sum()),'of',len(joined),'unmatched',joined[joined.GEOID.isna()][['hospital_id','county']].to_dict('records')[:10])
print('county-fips vs label mismatches',hopen[hopen.county!=hopen.county_fips5.map(target)][['hospital_id','county','county_fips5']].to_dict('records'))
