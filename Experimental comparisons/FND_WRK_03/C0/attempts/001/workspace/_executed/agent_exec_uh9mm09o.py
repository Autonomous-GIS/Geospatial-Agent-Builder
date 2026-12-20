import os,numpy as np,pandas as pd,fiona,rasterio
from rasterio.features import rasterize
from rasterio.windows import Window
from shapely.geometry import shape,box
from shapely.ops import transform as st
from shapely.strtree import STRtree
from pyproj import Transformer
p=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']; trans=Transformer.from_crs(4326,5070,always_xy=True).transform
tracts=[]
with fiona.open(p+'/tracts_pa.gpkg') as s:
 for f in s: tracts.append((str(f['properties']['GEOID']),st(trans,shape(f['geometry'])),dict(f['properties'])))
counties=[]
with fiona.open(p+'/counties.geojson') as s:
 for f in s:
  q=dict(f['properties'])
  if str(q['STATEFP']).zfill(2)=='42': counties.append((str(q['GEOID']).zfill(5),st(trans,shape(f['geometry'])),q))
def zonal(polys):
 geoms=[x[1] for x in polys]; tree=STRtree(geoms); counts=np.zeros(len(polys),dtype=np.int64)
 with rasterio.open(p+'/landcover_pa.tif') as ds:
  for r in range(0,ds.height,256):
   h=min(256,ds.height-r); transw=ds.transform*rasterio.Affine.translation(0,r)
   ids=tree.query(box(*rasterio.transform.array_bounds(h,ds.width,transw)))
   if not len(ids):continue
   labels=rasterize(((geoms[int(i)],int(i)+1) for i in ids),out_shape=(h,ds.width),transform=transw,fill=0,dtype='int32')
   land=ds.read(1,window=Window(0,r,ds.width,h)); ix=(land>=21)&(land<=24)&(labels>0)
   counts+=np.bincount(labels[ix],minlength=len(polys)+1)[1:]
 return counts
ct=zonal(tracts); cc=zonal(counties); acre=900/4046.8564224
acs=pd.read_csv(p+'/acs_pa.csv',dtype={'GEOID':str}); acs.GEOID=acs.GEOID.str.zfill(11)
tdf=pd.DataFrame([{'GEOID':gid,'county_geoid':gid[:5],'tract_name':q['NAMELSAD'],'developed_land_acres':ct[i]*acre} for i,(gid,g,q) in enumerate(tracts)])
tdf=tdf.merge(acs[['GEOID','total_population_est']],on='GEOID',how='left',validate='one_to_one').rename(columns={'total_population_est':'tract_population_acs_est'})
cmap=pd.DataFrame([{'county_geoid':gid,'county_name':q['NAME']} for gid,g,q in counties])
tdf=tdf.merge(cmap,on='county_geoid',how='left',validate='many_to_one')
agg=tdf.groupby('county_geoid').agg(tract_population_acs_est=('tract_population_acs_est','sum'),tract_developed_land_acres=('developed_land_acres','sum'),tract_count=('GEOID','count')).reset_index()
ind=pd.DataFrame({'county_geoid':[x[0] for x in counties],'county_developed_land_acres':cc*acre})
pop=pd.read_csv(p+'/county_population.csv',dtype={'GEOID':str}); pop=pop[pop.state_name.eq('Pennsylvania')].copy();pop['county_geoid']=pop.GEOID.str.zfill(5)
r=cmap.merge(agg,on='county_geoid',validate='one_to_one').merge(ind,on='county_geoid',validate='one_to_one').merge(pop[['county_geoid','population_2024']],on='county_geoid',validate='one_to_one')
r['population_difference_2024_minus_tract_acs']=r.population_2024-r.tract_population_acs_est
r['population_difference_pct_of_tract_acs']=100*r.population_difference_2024_minus_tract_acs/r.tract_population_acs_est
r['developed_land_difference_acres_county_minus_tract']=r.county_developed_land_acres-r.tract_developed_land_acres
r['developed_land_difference_pct_of_tract']=100*r.developed_land_difference_acres_county_minus_tract/r.tract_developed_land_acres
print('sum pop',r.tract_population_acs_est.sum(),r.population_2024.sum(),r.population_difference_2024_minus_tract_acs.sum())
print('land totals',r.tract_developed_land_acres.sum(),r.county_developed_land_acres.sum(),r.developed_land_difference_acres_county_minus_tract.sum())
print('land discrepancies\n',r.reindex(r.developed_land_difference_acres_county_minus_tract.abs().sort_values(ascending=False).index)[['county_name','tract_developed_land_acres','county_developed_land_acres','developed_land_difference_acres_county_minus_tract']].head(10).to_string(index=False))
print('pop discrepancies\n',r.reindex(r.population_difference_pct_of_tract_acs.abs().sort_values(ascending=False).index)[['county_name','tract_population_acs_est','population_2024','population_difference_2024_minus_tract_acs','population_difference_pct_of_tract_acs']].head(5).to_string(index=False))
print('missing pop',tdf.tract_population_acs_est.isna().sum(),'rows',len(tdf),len(r))