import os, pandas as pd, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(os.path.join(D,'hospitals.csv')); c=gpd.read_file(os.path.join(D,'counties.geojson'))
print('hospital states',h.state.value_counts().head(15).to_dict(), 'TX',sum(h.state.eq('TX')))
print('county states',c.STATEFP.value_counts().to_dict())
tx=h[h.state.eq('TX')]
print('TX sample',tx.shape,tx[['county','county_fips','latitude','longitude']].head().to_string(index=False))
print('TX county polys',c[c.STATEFP.eq('48')].shape, c[c.STATEFP.eq('48')][['GEOID','NAME']].head().to_string(index=False))
print('versions',gpd.__version__)
print('geom types',c.geometry.geom_type.value_counts().to_dict(),'valid',c.geometry.is_valid.sum(),'empty',c.geometry.is_empty.sum(),'crs',c.crs)