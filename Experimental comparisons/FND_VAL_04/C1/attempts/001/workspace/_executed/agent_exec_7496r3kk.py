import geopandas as gpd, pandas as pd, numpy as np, os, shapely, json, textwrap
from pyproj import CRS
from shapely import STRtree
root=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']
county_ll=gpd.read_file(os.path.join(root,'counties.geojson'),where="GEOID='53033'")
tracts_ll=gpd.read_file(os.path.join(root,'tracts_wa.gpkg'),layer='tracts',where="STATEFP='53' AND COUNTYFP='033'")
roads_ll=gpd.read_file(os.path.join(root,'roads_wa.gpkg'),layer='roads',columns=['LINEARID','FULLNAME','RTTYP','MTFCC','county_geoid'])
county=county_ll.to_crs(32610); tracts_m=tracts_ll.to_crs(32610).sort_values('GEOID').reset_index(drop=True); cu=county.geometry.union_all()
core={'S1100','S1200','S1400','S1630','S1640','S1730','S1740'}
extended={'S1500','S1750','S1780'}; paths={'S1710','S1720','S1820'}; allcodes=core|extended|paths
# Filter classes, project, clip to official King County boundary.
raw=roads_ll[roads_ll.MTFCC.isin(allcodes)].copy().reset_index(drop=True)
raw_count=len(raw)
projected=raw.to_crs(32610)
clip=projected.copy(); clip.geometry=shapely.intersection(clip.geometry.array,cu)
clip=clip.loc[~clip.geometry.is_empty & clip.geometry.notna()].copy()
clip=clip.loc[clip.geometry.length>1e-7].copy()
# Stable-key duplicate cleanup: repeated same LINEARID + exactly same post-clip geometry indicates a duplicated feature row; retain one.
clip['geom_key']=clip.geometry.to_wkb(hex=True)
clip=clip.sort_values(['LINEARID','county_geoid'],na_position='last').drop_duplicates(['LINEARID','geom_key'],keep='first').copy()
clip['len_m']=clip.geometry.length
spatial_core=clip[clip.MTFCC.isin(core)].reset_index(drop=True)
county_core_m=float(spatial_core.len_m.sum()); county_by=spatial_core.groupby('MTFCC').len_m.sum().to_dict()
# County attribute-based estimates: full county-tagged original geometry vs clipped county-tagged records.
county_tag=projected[projected.county_geoid.eq('53033') & projected.MTFCC.isin(core)].copy()
county_tag['geom_key']=county_tag.geometry.to_wkb(hex=True)
county_tag=county_tag.sort_values(['LINEARID'],na_position='last').drop_duplicates(['LINEARID','geom_key'])
tagged_full_m=float(county_tag.geometry.length.sum())
tagclip=county_tag.copy(); tagclip.geometry=shapely.intersection(tagclip.geometry.array,cu); tagclip=tagclip[~tagclip.geometry.is_empty & tagclip.geometry.notna()].copy();tagclip=tagclip[tagclip.geometry.length>1e-7].copy();tagged_clip_m=float(tagclip.geometry.length.sum())
# Inclusive, spatially clipped estimate for all codes
all_selected_m=float(clip.len_m.sum()); ext_m=float(clip[clip.MTFCC.isin(extended)].len_m.sum()); path_m=float(clip[clip.MTFCC.isin(paths)].len_m.sum())
# Tract exclusive allocation. Portions not covered by tracts remain explicit, not arbitrarily assigned.
tree=STRtree(tracts_m.geometry.array); pairs=tree.query(spatial_core.geometry.array,predicate='intersects')
byroad={}
for ri,ti in zip(pairs[0],pairs[1]):byroad.setdefault(int(ri),[]).append(int(ti))
tract_code={}; tract_features={}; allocated=0.0; unallocated=0.0; unalloc_by_code={}
for ri,row in enumerate(spatial_core.itertuples()):
 geom=row.geometry; cand=sorted(set(byroad.get(ri,[])),key=lambda i:tracts_m.GEOID.iloc[i]); claimed=None; road_alloc=0.0
 for ti in cand:
  inter=geom.intersection(tracts_m.geometry.iloc[ti])
  if inter.is_empty: continue
  part=inter if claimed is None else inter.difference(claimed)
  lm=float(part.length)
  if lm>1e-7:
   gid=tracts_m.GEOID.iloc[ti]; d=tract_code.setdefault(gid,{})
   d[row.MTFCC]=d.get(row.MTFCC,0.0)+lm; tract_features[gid]=tract_features.get(gid,0)+1; road_alloc+=lm
  claimed=inter if claimed is None else shapely.union(claimed,inter)
 allocated+=road_alloc
 rem=max(0.,float(geom.length)-road_alloc); unallocated+=rem; unalloc_by_code[row.MTFCC]=unalloc_by_code.get(row.MTFCC,0)+rem
# Tract csv rows, no pseudo-tract for the gap.
base=tracts_ll[['GEOID','NAME','ALAND','AWATER']].copy().sort_values('GEOID').reset_index(drop=True)
for code in sorted(allcodes): base[f'{code}_km']=base.GEOID.map(lambda g:tract_code.get(g,{}).get(code,0.0)/1000)
base['recommended_road_km']=base.GEOID.map(lambda g:sum(tract_code.get(g,{}).get(c,0.0) for c in core)/1000)
base['recommended_road_mi']=base.recommended_road_km/1.609344
base['extended_vehicular_km']=base.GEOID.map(lambda g:sum(tract_code.get(g,{}).get(c,0.0) for c in extended)/1000)
base['nonmotorized_path_km']=base.GEOID.map(lambda g:sum(tract_code.get(g,{}).get(c,0.0) for c in paths)/1000)
base['all_selected_linework_km']=base.recommended_road_km+base.extended_vehicular_km+base.nonmotorized_path_km
tract_path=os.path.join(out,'tract_road_accounts.csv'); base.to_csv(tract_path,index=False,float_format='%.6f')
# Geodesic independent measurement check, on same unique clipped core centerlines.
geod=CRS.from_epsg(4326).get_geod(); geod_gdf=spatial_core.to_crs(4326)
geod_m=sum(geod.geometry_length(g) for g in geod_gdf.geometry)
# Exact overlap QA for different LINEARIDs: do not collapse these to geometric union because possible co-routed/distinct named records.
w=spatial_core.geometry.to_wkb(hex=True)
df=pd.DataFrame({'w':w,'length':spatial_core.len_m.to_numpy()})
g=df.groupby('w').agg(n=('length','size'),length=('length','first')); exact_overlap_groups=int((g.n>1).sum()); exact_overlap_rows=int(g.loc[g.n>1,'n'].sum()); exact_repeat_extra_m=float(((g.n-1)*g.length).sum())
# Input geometry checks and tract spatial mismatch.
tract_union=tracts_m.geometry.union_all(); tract_coverage=float(tract_union.intersection(cu).area/cu.area)
line_types=roads_ll.geometry.geom_type.value_counts().to_dict(); null_geoms=int(roads_ll.geometry.isna().sum()); empty_geoms=int(roads_ll.geometry.is_empty.sum())
# assembled reconciliation records
MILE=1609.344; county_km=county_core_m/1000
items=[
('Recommended county estimate','Planar length after spatial intersection with King County boundary; EPSG:32610 (UTM 10N), metres converted to km/mi','Core road MTFCCs S1100,S1200,S1400,S1630,S1640,S1730,S1740',len(spatial_core),county_core_m,'Headline measure; identical LINEARID+geometry duplicates removed.'),
('Tract aggregate, exclusive','Intersect same clipped core road features with census tracts; shared-border overlap assigned once to smallest GEOID','Same core MTFCCs',len(spatial_core),allocated,'Strict tract coverage only; excludes road portions falling outside union of supplied tracts.'),
('Unassigned county remainder','County-clipped core lines not covered by any supplied King County tract','Same core MTFCCs',len(spatial_core),unallocated,'Explicit geography remainder; not attributed to a tract.'),
('Tract sum + unassigned remainder','Exclusive tract aggregate plus unassigned remainder','Same core MTFCCs',len(spatial_core),allocated+unallocated,'Reconciles to county spatial estimate apart from sub-millimetre numeric tolerance.'),
('County-geoid tagged, untrimmed','Full geometries of records tagged county_geoid=53033; planar EPSG:32610','Same core MTFCCs',len(county_tag),tagged_full_m,'Attribute estimate includes feature portions outside county boundary.'),
('County-geoid tagged, boundary-clipped','County-tagged geometries intersected with King County polygon','Same core MTFCCs',len(tagclip),tagged_clip_m,'Attribute-tag subset differs from all geometry-selected lines.'),
('Ellipsoidal geodesic check','WGS84 ellipsoidal length of same county-clipped core geometries','Same core MTFCCs',len(spatial_core),geod_m,'Independent measurement method; verifies planar projection scale effect.'),
('All selected linework, spatially clipped','All selected road-associated and path MTFCCs, EPSG:32610; not the recommended headline','Core + vehicular ancillary + nonmotorized path codes',len(clip),all_selected_m,'Contains ancillary trails, parking/internal roads, walkways/stairs and bike paths.')]
rows=[]
for label,method,scope,n,m,notes in items:
 rows.append({'estimate':label,'method':method,'scope':scope,'feature_count':n,'length_km':m/1000,'length_mi':m/MILE,'difference_vs_recommended_county_km':m/1000-county_km,'difference_vs_recommended_county_pct':100*(m/1000-county_km)/county_km,'notes':notes})
rec_path=os.path.join(out,'length_reconciliation.csv'); pd.DataFrame(rows).to_csv(rec_path,index=False,float_format='%.6f')
# Validation report
code_km={k:v/1000 for k,v in county_by.items()}
tract_sum=base.recommended_road_km.sum(); delta=county_km-tract_sum
lines=[
'# King County road-length inventory — validation and method',
'',
'## Recommended reporting measure',
'',
f'Report **{county_km:,.1f} km ({county_core_m/MILE:,.1f} mi)** as the countywide road-centerline total. This is the sum of features clipped to the supplied King County boundary, with the recommended core scope defined as TIGER MTFCC **S1100, S1200, S1400, S1630, S1640, S1730, and S1740**. It includes primary/secondary/local roads, ramps, service drives, alleys, and private roads. Count both mapped carriageways where supplied; the value is feature-record centerline length, not unique named-route mileage, pavement length, lane mileage, or traveled route distance.',
'',
'The definition excludes vehicular trails (S1500), internal roads (S1750), parking-lot roads (S1780), walkways/stairs (S1710/S1720), and bike paths (S1820) from the headline. These remain separately available in `tract_road_accounts.csv` as code-specific columns and grouped ancillary totals. The choice avoids mixing pedestrian/bicycle paths and parking circulation into a road mileage measure; if the intended inventory is every mapped transportation line, use the broader totals as a separate measure and label it clearly.',
'',
'## Inputs and processing',
'',
'- Inputs: `roads_wa.gpkg` (`roads` layer), `counties.geojson` (King County GEOID 53033), and `tracts_wa.gpkg` (`tracts` layer; STATEFP 53, COUNTYFP 033). The files do not provide an explicit vintage in the attributes inspected.',
'- CRS: all source layers declare EPSG:4326. Geometries were transformed—not relabeled—to **EPSG:32610 (WGS 84 / UTM zone 10N)** for planar measurement, intersection, and tract assignment. UTM zone 10 is appropriate for this compact King County study area. Lengths are converted from metres to kilometres and international miles (1 mi = 1,609.344 m).',
'- Spatial county selection: all Washington line features in the selected MTFCC scope were intersected with the supplied King County polygon before measuring. This includes any road geometry crossing the county boundary only to the extent inside King County.',
'- Duplicate treatment: exact repeats of both `LINEARID` and clipped geometry were counted once (same feature duplicated in the source, notably county-tagged copies). Exact coincident geometry with different LINEARIDs was **not** dissolved or removed because distinct road records/names may share a centerline. Thus the result is a deduplicated feature-record sum, not unique geometric coverage.',
'- Tract aggregation: each clipped core road was intersected with King County tract polygons. Positive-length portions on shared tract boundaries are assigned once, deterministically to the intersecting tract with the lexicographically smallest GEOID. No polygon-area weighting was used.',
'',
'## Reconciliation results',
'',
f'- County spatial estimate: **{county_km:,.3f} km ({county_core_m/MILE:,.3f} mi)** across {len(spatial_core):,} clipped core-road features.',
f'- Sum of strict tract allocations: **{tract_sum:,.3f} km ({tract_sum/MILE:,.3f} mi)** across {len(base):,} tracts, {delta:,.3f} km ({100*delta/county_km:.3f}%) below the county estimate.',
f'- County road length outside the union of supplied tract polygons: **{unallocated/1000:,.3f} km ({unallocated/MILE:,.3f} mi)**. This accounts for the tract/county discrepancy; it is left unassigned rather than guessed into a tract. County total = tract sum + unassigned remainder to within {abs(county_core_m-allocated-unallocated):.6f} m.',
f'- The supplied tract union covers {tract_coverage*100:.3f}% of the county polygon area, confirming a boundary/coverage mismatch. Tract-derived aggregate should therefore not be substituted for countywide total without retaining the unassigned remainder.',
f'- County-geoid-tagged full-feature estimate: **{tagged_full_m/1000:,.3f} km**, {100*(tagged_full_m/1000/county_km-1):+.3f}% relative to recommended. After boundary clipping, county-tagged roads total **{tagged_clip_m/1000:,.3f} km** ({100*(tagged_clip_m/1000/county_km-1):+.3f}%). The full-feature excess reflects portions outside the boundary; the remaining clipped-tag difference reflects county-code assignment/coverage versus a geometric boundary selection. Prefer the latter spatially clipped measure.',
f'- Independent WGS84 ellipsoidal length: **{geod_m/1000:,.3f} km**, {100*(geod_m/county_core_m-1):+.3f}% from the UTM planar result. This small difference supports using the planar method for this local area.',
f'- Broad all-selected-linework total is **{all_selected_m/1000:,.3f} km ({all_selected_m/MILE:,.3f} mi)**, {100*(all_selected_m/county_core_m-1):.3f}% over the recommended core measure. It adds {ext_m/1000:.3f} km of vehicular ancillary categories and {path_m/1000:.3f} km of walkway/stair/bike-path categories.',
'',
'## QA and limitations',
'',
f'- Washington roads layer: {len(roads_ll):,} records; selected MTFCC scope: {raw_count:,} records; geometry types in source: `{line_types}`; null geometries: {null_geoms}; empty geometries: {empty_geoms}. The supplied roads layer contained no non-line geometries in this run; all selected clipped records had positive length.',
f'- Exact geometry overlaps were inspected: {exact_overlap_groups:,} clipped-core geometry groups ({exact_overlap_rows:,} records) contain identical linework and add {exact_repeat_extra_m/1000:,.3f} km beyond a geometric union. Since most overlap groups have different LINEARIDs (often distinct names), they were retained under the record-sum definition; a physical-coverage metric would need adjudication, not blind dissolve.',
f'- MTFCC length totals in the recommended county estimate (km): '+', '.join(f'{k} {v:,.3f}' for k,v in sorted(code_km.items()))+'.',
'- Feature lengths were measured as centerline geometry. Source positional accuracy, completeness, temporal vintage, private-road completeness, and whether overlapping features represent duplicate real-world roads cannot be established from the supplied files alone.',
'- Output precision is shown to three decimals in this report for reconciliation; CSVs store six decimal places for repeatable calculations, but that does not imply source-data accuracy at that scale.'
]
md='\n'.join(lines)+'\n'
open(os.path.join(out,'validation.md'),'w').write(md)
print('final county km mi',county_km,county_core_m/MILE,'tract',tract_sum,'remainder',delta,'unalloc class',unalloc_by_code)
print('county tagged full/clipped',tagged_full_m/1000,tagged_clip_m/1000,'geod',geod_m/1000,'all',all_selected_m/1000,'extended/path',ext_m/1000,path_m/1000)
print('csvs',[(f,os.path.getsize(os.path.join(out,f))) for f in ['tract_road_accounts.csv','length_reconciliation.csv','validation.md']])
