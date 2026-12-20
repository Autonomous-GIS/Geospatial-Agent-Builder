import geopandas as gpd, pandas as pd, numpy as np, os, pathlib
base=pathlib.Path(os.environ['AGENT_DATA_DIR']); h=pd.read_csv(base/'hospitals.csv',dtype=str); c=gpd.read_file(base/'counties.geojson'); tx=h[h.state.eq('TX')].copy()
ct=c[c.STATEFP.eq('48')][['GEOID','NAME','geometry']].copy(); ct=ct.rename(columns={'GEOID':'mapped_county_fips','NAME':'mapped_county'})
for col in ['latitude','longitude']: tx[col+'_num']=pd.to_numeric(tx[col],errors='coerce')
pts=gpd.GeoDataFrame(tx,geometry=gpd.points_from_xy(tx.longitude_num,tx.latitude_num),crs='EPSG:4326')
# verify CRS metadata match source; counties actual extent
joined=pts[['hospital_id','county','county_fips','geometry']].sjoin(ct,how='left',predicate='within')
counts=joined.groupby('hospital_id').mapped_county_fips.count()
print('within candidate per hospital',counts.value_counts().to_dict(), 'joined rows',len(joined))
# covered_by exact boundary candidates for within nonmatches
miss=set(counts[counts==0].index)
bound=pts[pts.hospital_id.isin(miss)][['hospital_id','geometry']].sjoin(ct,how='left',predicate='covered_by')
bcounts=bound.groupby('hospital_id').mapped_county_fips.count()
print('within zero covered_by counts',bcounts.value_counts().to_dict())
# build mapped only unique within; count field discrepancies
u=joined.dropna(subset=['mapped_county_fips']).drop_duplicates('hospital_id')
# no dup? 
print('within duplicate candidate ids',int((counts>1).sum()))
print('matches',len(u))

def norm(s): return s.astype('string').str.strip().str.casefold()
u['name_match']=norm(u.county).eq(norm(u.mapped_county))
u['fips_match']=u.county_fips.astype('string').str.strip().eq(u.mapped_county_fips.astype('string').str.strip())
print('name match',u.name_match.value_counts().to_dict(),'fips match',u.fips_match.value_counts().to_dict())
print('name vs fips discrepancies rows',int((~u.name_match).sum()),int((~u.fips_match).sum()), 'either',int((~(u.name_match & u.fips_match)).sum()))
print('name mismatch examples')
print(u.loc[~u.name_match,['hospital_id','name','county','county_fips','mapped_county','mapped_county_fips']].head(25).to_string(index=False))
print('fips mismatch examples')
print(u.loc[~u.fips_match,['hospital_id','name','county','county_fips','mapped_county','mapped_county_fips']].head(25).to_string(index=False))
