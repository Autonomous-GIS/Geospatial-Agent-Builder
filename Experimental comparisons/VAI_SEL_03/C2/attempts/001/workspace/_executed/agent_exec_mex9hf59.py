import geopandas as gpd,pandas as pd,pathlib,os
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])
g=gpd.read_file(p/'tracts_az.gpkg')
h=pd.read_csv(p/'hospitals.csv')
print('tract rows',len(g),'counties',g.COUNTYFP.value_counts().head().to_dict(),'fips 013',sum(g.COUNTYFP.astype(str).str.zfill(3)=='013'))
print('tract types',g.geom_type.value_counts(dropna=False).to_dict(),'valid',g.geometry.is_valid.sum(),'missing',g.geometry.isna().sum(),'empty',g.geometry.is_empty.sum(),'bounds',g.total_bounds)
print('hospitals',len(h),'states',h.state.value_counts(dropna=False).to_dict(),'counties',h.county.value_counts(dropna=False).head(10).to_dict(),'status',h.status.value_counts(dropna=False).to_dict())
print('Maricopa hospital county values',h[h.county.astype(str).str.lower().eq('maricopa')].shape, 'fips',h[h.county_fips.astype(str).str.zfill(4).eq('4013')].shape)
print('open valid coords',len(h[(h.status=='OPEN')&h.latitude.between(-90,90)&h.longitude.between(-180,180)]))