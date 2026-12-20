import os, geopandas as gpd, pandas as pd, numpy as np, rasterio
from pathlib import Path
from rasterio.mask import mask
from shapely.ops import unary_union
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
tracts=gpd.read_file(D/'tracts_pa.gpkg'); counties=gpd.read_file(D/'counties.geojson'); tr=pd.read_csv(W/'tract_accounts.csv',dtype={'tract_geoid':str,'county_fips':str}); cr=pd.read_csv(W/'county_reconciliation.csv',dtype={'county_geoid':str})
tracts['GEOID']=tracts.GEOID.astype(str).str.zfill(11); counties['GEOID']=counties.GEOID.astype(str).str.zfill(5); tracts['county_geoid']=tracts.GEOID.str[:5]
pa=counties[counties.STATEFP.astype(str).str.zfill(2)=='42'].to_crs('EPSG:5070'); tt=tracts.to_crs('EPSG:5070')
with rasterio.open(D/'landcover_pa.tif') as src:
 def ndev(g):
  a=mask(src,[g],crop=True,all_touched=False,filled=False)[0][0]; v=~np.ma.getmaskarray(a)
  return int(np.isin(a.data[v],[21,22,23,24]).sum())
 rows=[]
 for _,c in pa.iterrows():
  geoms=tt.loc[tt.county_geoid==c.GEOID,'geometry'].tolist(); union=unary_union(geoms)
  s=int(tr.loc[tr.county_fips==c.GEOID,'developed_pixel_count'].sum()); u=ndev(union); direct=ndev(c.geometry)
  only=ndev(union.difference(c.geometry)); gap=ndev(c.geometry.difference(union))
  rows.append((c.GEOID,s,u,direct,s-u,only,gap,only-gap,u-direct))
 diag=pd.DataFrame(rows,columns=['county_geoid','tract_sum','tract_union','county_direct','overlap_excess','tract_only_outside_county','county_only_uncovered','outside_minus_gap','union_minus_direct'])
 print('identity max', (diag.tract_sum-diag.tract_union-diag.overlap_excess).abs().max(),(diag.tract_union-diag.county_direct-diag.outside_minus_gap).abs().max())
 print('aggregate',diag[['tract_sum','tract_union','county_direct','overlap_excess','tract_only_outside_county','county_only_uncovered','outside_minus_gap','union_minus_direct']].sum().to_string())
 cr=cr.merge(diag.drop(columns=['tract_sum','tract_union','county_direct']),on='county_geoid',validate='one_to_one')
 cr.to_csv(W/'county_reconciliation.csv',index=False,float_format='%.6f')
 print('largest local residual decomposition:'); print(cr.assign(abs=cr.tract_minus_direct_developed_pixels.abs()).nlargest(8,'abs')[['county_geoid','county_name','tract_minus_direct_developed_pixels','overlap_excess','tract_only_outside_county','county_only_uncovered','outside_minus_gap','union_minus_direct']].to_string(index=False))
