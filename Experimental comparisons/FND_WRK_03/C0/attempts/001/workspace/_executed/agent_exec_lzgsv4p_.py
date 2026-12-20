import os, numpy as np, pandas as pd, fiona, rasterio
from rasterio.features import rasterize
from rasterio.windows import Window
from shapely.geometry import shape, box
from shapely.ops import transform as shp_transform
from shapely.strtree import STRtree
from pyproj import Transformer

D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']; CRS_TRANS=Transformer.from_crs('EPSG:4326','EPSG:5070',always_xy=True).transform
# Read and project input boundaries
tracts=[]
with fiona.open(D+'/tracts_pa.gpkg',layer='tracts') as src:
    for f in src:
        pr=dict(f['properties']); tracts.append((str(pr['GEOID']).zfill(11),shp_transform(CRS_TRANS,shape(f['geometry'])),pr))
counties=[]
with fiona.open(D+'/counties.geojson') as src:
    for f in src:
        pr=dict(f['properties'])
        if str(pr['STATEFP']).zfill(2)=='42':
            counties.append((str(pr['GEOID']).zfill(5),shp_transform(CRS_TRANS,shape(f['geometry'])),pr))

def developed_pixel_counts(features):
    geoms=[x[1] for x in features]; tree=STRtree(geoms); result=np.zeros(len(features),dtype=np.int64)
    with rasterio.open(D+'/landcover_pa.tif') as ds:
        assert ds.crs.to_epsg()==5070 and ds.res==(30.0,30.0)
        for row in range(0,ds.height,256):
            height=min(256,ds.height-row); trans=ds.transform*rasterio.Affine.translation(0,row)
            candidates=tree.query(box(*rasterio.transform.array_bounds(height,ds.width,trans)))
            if not len(candidates): continue
            labels=rasterize(((geoms[int(i)],int(i)+1) for i in candidates),out_shape=(height,ds.width),transform=trans,fill=0,dtype='int32')
            lc=ds.read(1,window=Window(0,row,ds.width,height))
            isdev=(lc>=21)&(lc<=24)&(labels>0)
            result += np.bincount(labels[isdev],minlength=len(features)+1)[1:]
    return result

tract_pixels=developed_pixel_counts(tracts); county_pixels=developed_pixel_counts(counties)
ACRE_PER_PIXEL=900/4046.8564224
acs=pd.read_csv(D+'/acs_pa.csv',dtype={'GEOID':str})
acs['GEOID']=acs.GEOID.str.zfill(11)
tract_accounts=pd.DataFrame([{'GEOID':g,'county_GEOID':g[:5],'tract_name':p['NAMELSAD'],'developed_pixels':int(tract_pixels[i]),'developed_land_acres':tract_pixels[i]*ACRE_PER_PIXEL} for i,(g,geom,p) in enumerate(tracts)])
tract_accounts=tract_accounts.merge(acs[['GEOID','total_population_est']],on='GEOID',how='left',validate='one_to_one').rename(columns={'total_population_est':'population_acs_est'})
county_names=pd.DataFrame([{'county_GEOID':g,'county_name':p['NAME']} for g,geom,p in counties])
tract_accounts=tract_accounts.merge(county_names,on='county_GEOID',how='left',validate='many_to_one')
tract_accounts=tract_accounts[['GEOID','county_GEOID','county_name','tract_name','population_acs_est','developed_pixels','developed_land_acres']].sort_values('GEOID')
# Independent county accounts, from county population input plus county GeoJSON zonal summary
tract_sum=tract_accounts.groupby('county_GEOID').agg(tract_count=('GEOID','size'),tract_population_acs_est=('population_acs_est','sum'),tract_developed_pixels=('developed_pixels','sum'),tract_developed_land_acres=('developed_land_acres','sum')).reset_index()
county_acct=pd.DataFrame([{'county_GEOID':g,'county_developed_pixels':int(county_pixels[i]),'county_developed_land_acres':county_pixels[i]*ACRE_PER_PIXEL} for i,(g,geom,p) in enumerate(counties)])
pop=pd.read_csv(D+'/county_population.csv',dtype={'GEOID':str})
pop=pop[pop.state_name.eq('Pennsylvania')].copy(); pop['county_GEOID']=pop.GEOID.str.zfill(5)
rec=county_names.merge(tract_sum,on='county_GEOID',validate='one_to_one').merge(county_acct,on='county_GEOID',validate='one_to_one').merge(pop[['county_GEOID','population_2024']],on='county_GEOID',validate='one_to_one')
rec['population_difference_2024_minus_tract_acs']=rec.population_2024-rec.tract_population_acs_est
rec['population_difference_pct_of_tract_acs']=100*rec.population_difference_2024_minus_tract_acs/rec.tract_population_acs_est
rec['developed_pixel_difference_county_minus_tract']=rec.county_developed_pixels-rec.tract_developed_pixels
rec['developed_land_difference_acres_county_minus_tract']=rec.county_developed_land_acres-rec.tract_developed_land_acres
rec['developed_land_difference_pct_of_tract']=100*rec.developed_land_difference_acres_county_minus_tract/rec.tract_developed_land_acres
rec=rec[['county_GEOID','county_name','tract_count','tract_population_acs_est','population_2024','population_difference_2024_minus_tract_acs','population_difference_pct_of_tract_acs','tract_developed_pixels','county_developed_pixels','developed_pixel_difference_county_minus_tract','tract_developed_land_acres','county_developed_land_acres','developed_land_difference_acres_county_minus_tract','developed_land_difference_pct_of_tract']].sort_values('county_GEOID')
# key/completeness checks
assert len(tract_accounts)==3446 and tract_accounts.GEOID.nunique()==3446
assert len(rec)==67 and rec.county_GEOID.nunique()==67
assert not tract_accounts.population_acs_est.isna().any() and not rec.isna().any().any()
assert int(tract_accounts.population_acs_est.sum())==int(rec.tract_population_acs_est.sum())
assert int(rec.population_2024.sum())==13078751
# Save human-readable, reproducible tables
tract_accounts['population_acs_est']=tract_accounts.population_acs_est.astype('int64')
tract_accounts['developed_land_acres']=tract_accounts.developed_land_acres.round(2)
rec['tract_population_acs_est']=rec.tract_population_acs_est.astype('int64')
rec['population_2024']=rec.population_2024.astype('int64')
rec['population_difference_2024_minus_tract_acs']=rec.population_difference_2024_minus_tract_acs.astype('int64')
rec['population_difference_pct_of_tract_acs']=rec.population_difference_pct_of_tract_acs.round(3)
rec['tract_developed_land_acres']=rec.tract_developed_land_acres.round(2); rec['county_developed_land_acres']=rec.county_developed_land_acres.round(2)
rec['developed_land_difference_acres_county_minus_tract']=rec.developed_land_difference_acres_county_minus_tract.round(2)
rec['developed_land_difference_pct_of_tract']=rec.developed_land_difference_pct_of_tract.round(3)
tract_accounts.to_csv(W+'/tract_accounts.csv',index=False)
rec.to_csv(W+'/county_reconciliation.csv',index=False)
# Source-accounting totals and discrepancy diagnostics
abs_land=float(np.abs(rec.developed_land_difference_acres_county_minus_tract).sum())
net_land=float(rec.developed_land_difference_acres_county_minus_tract.sum())
tractpop=int(rec.tract_population_acs_est.sum()); countypop=int(rec.population_2024.sum())
large=rec.assign(absdiff=rec.developed_land_difference_acres_county_minus_tract.abs()).nlargest(5,'absdiff')[['county_name','developed_land_difference_acres_county_minus_tract']]
workflow=f'''# Pennsylvania population and developed-land accounts

## Deliverables and definitions
- `tract_accounts.csv`: one row for each of the 3,446 Pennsylvania census tracts. `population_acs_est` is the supplied ACS tract population estimate; `developed_pixels` and `developed_land_acres` are the tract's count and area of developed land-cover pixels.
- `county_reconciliation.csv`: 67 county rows. County population and county developed land are independently accounted from the supplied county-level population file and county GeoJSON, respectively. `tract_*` columns are sums of the tract accounts; difference columns are county independent account minus tract aggregate. Percent differences use the tract aggregate as denominator.

Developed land is defined as land-cover codes 21, 22, 23, and 24 (the developed intensity classes). The supplied `landcover_pa.tif` has 30 m by 30 m cells in EPSG:5070; each included pixel represents 900 m² = {ACRE_PER_PIXEL:.9f} acres. Code 0 and all other land-cover codes are excluded. Acres are rounded to 0.01 in the deliverable; pixel counts are retained for auditability.

## Method
1. Read tract polygons from `tracts_pa.gpkg` and select Pennsylvania county polygons (`STATEFP=42`) from `counties.geojson`. Reproject both from EPSG:4326 to the raster's EPSG:5070.
2. For each geography layer separately, rasterize polygons against the land-cover grid, assigning pixels by the standard pixel-center rule (all-touched is off). Process raster in 256-row strips; count pixels with codes 21–24 by polygon ID. Independent county and tract overlays are intentional; county raster counts do not come from summing tract counts.
3. Join tract population by 11-digit GEOID from `acs_pa.csv`. County population comes separately from Pennsylvania rows in `county_population.csv`, keyed by 5-digit county GEOID. Sum tract populations and tract pixel counts by the first five GEOID digits, then compare with each independent county account.
4. Check one-to-one key coverage, 3,446 unique tract records, 67 counties, and no missing tract population or county matches. Population sums in the reconciliation equal the tract table's population sum.

## Reconciliation and interpretation
The tract population sum is **{tractpop:,}**; the independent county population total is **{countypop:,}**, a difference of **{countypop-tractpop:+,}** ({(countypop-tractpop)/tractpop*100:.3f}% of the tract aggregate). This is not an arithmetic failure: the inputs are distinct published population products and the county file is explicitly a 2024 estimate, while the supplied ACS tract file does not identify a reference period in its columns. The accounts should not be expected to match exactly; county-to-tract differences reflect source/time-period and estimation differences.

Tract-summed developed land is **{rec.tract_developed_land_acres.sum():,.2f} acres**; independent county-overlay developed land is **{rec.county_developed_land_acres.sum():,.2f} acres**. The net county-minus-tract difference is **{net_land:+,.2f} acres** ({net_land/rec.tract_developed_land_acres.sum()*100:.3f}%), while the sum of absolute county differences is **{abs_land:,.2f} acres**. The small net difference masks county-level variation (largest absolute differences: {', '.join(f"{x.county_name} {x.developed_land_difference_acres_county_minus_tract:+,.2f} ac" for x in large.itertuples())}). These are independently rasterized boundary allocations, and the tract and county boundary files are separate geographic inputs. Boundary vintage/geometry differences and pixel-center assignment can shift developed pixels between geographies; these shifts partially cancel statewide. They are not population differences, nor evidence that one account was forced to balance to the other.

## Limitations
These are estimates from the supplied files, not a claim of current population or ground-verified developed acreage. Raster category definitions are inferred from the standard numeric class codes; the supplied raster does not include a separate metadata document. Rasterization counts whole pixel centers, so narrow boundary slivers are not fractional-area allocated. County boundary/data vintage metadata beyond the provided files is unavailable. Population difference percentages are relative to tract ACS sums; developed-land difference percentages are relative to the tract pixel-derived acres.
'''
open(W+'/workflow.md','w').write(workflow)
print('created:',[(f,os.path.getsize(W+'/'+f)) for f in ['tract_accounts.csv','county_reconciliation.csv','workflow.md']])
print('totals:',tractpop,countypop,net_land,abs_land,'land gross counties')
print('largest land diffs:',large.to_dict('records'))