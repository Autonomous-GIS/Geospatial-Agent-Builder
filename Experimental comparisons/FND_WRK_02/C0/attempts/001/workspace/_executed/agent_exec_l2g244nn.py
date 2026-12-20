import os, geopandas as gpd, pandas as pd, numpy as np, rasterio
from rasterio.features import geometry_mask
from rasterio.windows import from_bounds, Window
from shapely.geometry import mapping
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
acs=pd.read_csv(os.path.join(D,'acs_pa.csv'),dtype={'GEOID':str})
acs['GEOID']=acs.GEOID.str.zfill(11); acs['county']=acs.county.astype(str).str.zfill(3); acs['state']=acs.state.astype(str).str.zfill(2)
c=acs[(acs.state=='42')&(acs.county=='027')].copy()
c['poverty_rate']=c.below_poverty_est/c.poverty_universe_est.where(c.poverty_universe_est>0)
tr= gpd.read_file(os.path.join(D,'tracts_pa.gpkg')); tr['GEOID']=tr.GEOID.astype(str).str.zfill(11)
t=tr[tr.GEOID.str.startswith('42027')].copy()
land_rows=[]
with rasterio.open(os.path.join(D,'landcover_pa.tif')) as r:
 for _,row in t.to_crs(r.crs).iterrows():
  geom=row.geometry
  win=from_bounds(*geom.bounds,transform=r.transform).round_offsets().round_lengths()
  c0=max(0,int(win.col_off)); rr0=max(0,int(win.row_off)); c1=min(r.width,int(win.col_off+win.width)); rr1=min(r.height,int(win.row_off+win.height))
  win=Window(c0,rr0,max(0,c1-c0),max(0,rr1-rr0))
  arr=r.read(1,window=win)
  mask=geometry_mask([mapping(geom)],out_shape=arr.shape,transform=r.window_transform(win),invert=True,all_touched=False)
  vals=arr[mask]
  land=(vals!=0)&(vals!=11)
  dev=np.isin(vals,[21,22,23,24])&land
  land_rows.append({'GEOID':row.GEOID,'developed_pixels':int(dev.sum()),'land_pixels':int(land.sum()),'developed_share':float(dev.sum()/land.sum()) if land.sum() else np.nan})
land=pd.DataFrame(land_rows)
d=c.merge(land,on='GEOID',validate='one_to_one').merge(t[['GEOID','NAMELSAD','ALAND','AWATER','geometry']],on='GEOID',validate='one_to_one')
med_p=float(d.poverty_rate.median(skipna=True)); med_l=float(d.developed_share.median(skipna=True))
d['poverty_above_median']=d.poverty_rate>med_p
d['developed_above_median']=d.developed_share>med_l
d['joint_screen']=d.poverty_above_median & d.developed_above_median
# form output preserving tract geometry from source
out=gpd.GeoDataFrame(d,geometry='geometry',crs=t.crs)
out['tract_name']=out['NAME']
out['county_median_poverty_rate']=med_p
out['county_median_developed_share']=med_l
cols=['GEOID','tract_name','poverty_universe_est','below_poverty_est','poverty_rate','county_median_poverty_rate','poverty_above_median','developed_pixels','land_pixels','developed_share','county_median_developed_share','developed_above_median','joint_screen','ALAND','AWATER','geometry']
out=out[cols].sort_values('GEOID').reset_index(drop=True)
# CSV excludes geometry
csvpath=os.path.join(W,'tract_joint_screen.csv'); gpkgpath=os.path.join(W,'tract_joint_screen.gpkg')
out.drop(columns='geometry').to_csv(csvpath,index=False,float_format='%.8f')
out.to_file(gpkgpath,layer='tract_joint_screen',driver='GPKG',index=False)
# Method doc
md=f'''# Centre County tract joint screen

## Result
The screen identifies **{int(out.joint_screen.sum())} of {len(out)}** Centre County census tracts as above the county tract median on both estimated poverty rate and developed-land share. The strict county medians are **{med_p:.8f}** ({med_p*100:.4f}%) for poverty and **{med_l:.8f}** ({med_l*100:.4f}%) for developed-land share. The CSV and GeoPackage contain all 41 county tracts, including the individual threshold flags and the joint indicator; filter `joint_screen == True` for the selected set.

## Inputs and geographic join
- `acs_pa.csv`: filtered to Pennsylvania (`state = 42`) and Centre County (`county = 027`); joined by 11-character tract `GEOID`.
- `tracts_pa.gpkg`: tract boundaries filtered to GEOIDs beginning `42027`. All 41 ACS records matched one-to-one to a boundary.
- `landcover_pa.tif`: 30 m land-cover raster in EPSG:5070. Boundaries were reprojected to the raster CRS for pixel counting.

## Measures and thresholds
- **Estimated poverty rate** = `below_poverty_est / poverty_universe_est`. A zero or missing poverty universe is treated as undefined (not zero); undefined rates are excluded from the poverty median and cannot pass the poverty threshold. The median is the ordinary median (50th percentile) of available tract rates, unweighted by population.
- **Developed-land share** = count of in-tract raster cell centers classified as developed (codes 21, 22, 23, or 24) divided by count of in-tract cell centers with valid land-cover codes, excluding code 0 (NoData) and code 11 (open water). This represents share of classified non-water land, not a population-weighted measure. Pixel counts were made with a center-in-polygon rule (`all_touched=False`); every valid cell has equal area because the raster is 30 m.
- For each measure, the county tract median is computed independently over available tract values. `above_median` means strictly greater than the median; equality does not qualify. `joint_screen` is true only when both flags are true.

## Output fields
`poverty_rate` and `developed_share` are proportions on [0,1]; corresponding county medians are repeated per tract for transparent thresholding. `developed_pixels` and `land_pixels` are pixel counts used in the developed share. The GeoPackage includes the same attributes and tract geometries (source CRS EPSG:4326); the CSV is nonspatial.

## Interpretation / limits
This is a relative screening, not a statistical significance test or causal assessment. Estimates are used as supplied; no uncertainty bounds or margins of error were present in the inputs. Raster cell counts are a discrete approximation to tract land area, and the treatment of water and NoData is as defined above.
'''
open(os.path.join(W,'methods.md'),'w').write(md)
print('median poverty',med_p,'median developed',med_l,'n',len(out),'joint',int(out.joint_screen.sum()))
print(out.loc[out.joint_screen,['GEOID','tract_name','poverty_rate','developed_share']].to_string(index=False))
print('saved',[(x,os.path.getsize(os.path.join(W,x))) for x in ['tract_joint_screen.csv','tract_joint_screen.gpkg','methods.md']])