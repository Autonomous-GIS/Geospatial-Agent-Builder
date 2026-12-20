import geopandas as gpd, pandas as pd, numpy as np, os, time, json, shapely
from shapely import STRtree
from pyproj import CRS
root=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']; os.makedirs(out,exist_ok=True)
county_ll=gpd.read_file(os.path.join(root,'counties.geojson'),where="GEOID='53033'")
tracts_ll=gpd.read_file(os.path.join(root,'tracts_wa.gpkg'),layer='tracts',where="STATEFP='53' AND COUNTYFP='033'")
roads_ll=gpd.read_file(os.path.join(root,'roads_wa.gpkg'),layer='roads',columns=['LINEARID','FULLNAME','RTTYP','MTFCC','county_geoid'])
assert county_ll.crs and tracts_ll.crs and roads_ll.crs
# Scopes: report a reproducible core inventory, with ancillary categories kept separate.
core={'S1100','S1200','S1400','S1630','S1640','S1730','S1740'}
extended={'S1500','S1750','S1780'}
other={'S1710','S1720','S1820'}
county=county_ll.to_crs(32610); tracts=tracts_ll.to_crs(32610)
roads=roads_ll[roads_ll.MTFCC.isin(core|extended|other)].copy().reset_index(drop=True).to_crs(32610)
cu=county.geometry.union_all()
# Preserve source feature indices and separate county-code and spatial selection.
roads['src_idx']=np.arange(len(roads))
coded=roads[roads.county_geoid.eq('53033')].copy()
coded_core=coded[coded.MTFCC.isin(core)]
# Full feature lengths for county-code estimate; clip selected statewide lines to official county polygon for spatial estimate.
coded_full_by=coded_core.groupby('MTFCC').geometry.apply(lambda s:s.length.sum())
coded_full=float(coded_core.geometry.length.sum())
# Use vectorized Shapely intersection for geometry clip.
clip=roads.copy()
clip.geometry=shapely.intersection(clip.geometry.array,cu)
clip=clip[~clip.geometry.is_empty & clip.geometry.notna()].copy()
clip=clip[clip.geometry.length>0].copy()
clip['len_m']=clip.geometry.length
spatial_core=clip[clip.MTFCC.isin(core)]
county_core_m=float(spatial_core.len_m.sum())
county_core_by=spatial_core.groupby('MTFCC').len_m.sum()
# County-geoid records clipped to county polygon, to isolate selection/attribution vs boundary-edge effects.
coded_clip=clip[clip.county_geoid.eq('53033') & clip.MTFCC.isin(core)]
coded_clipped_m=float(coded_clip.len_m.sum())
# Assign every unique clipped road segment to a single census tract. Any exact shared-boundary linework goes to the lowest GEOID among intersecting tracts.
# STRtree candidate pairs; process by road and sorted GEOID, subtracting already assigned linework to prevent boundary double counting.
tracts=tracts.sort_values('GEOID').reset_index(drop=True)
tree=STRtree(tracts.geometry.array)
pairs=tree.query(spatial_core.geometry.array,predicate='intersects')
byroad={}
for ri,ti in zip(pairs[0],pairs[1]): byroad.setdefault(int(ri),[]).append(int(ti))
tract_lengths={}
tract_code_lengths={}
tract_piece_count={}
unallocated=0.0; allocated=0.0
for ri,row in enumerate(spatial_core.itertuples()):
    geom=row.geometry
    cand=sorted(set(byroad.get(ri,[])),key=lambda i:tracts.iloc[i].GEOID)
    claimed=None; sumlen=0.0
    for ti in cand:
        inter=geom.intersection(tracts.geometry.iloc[ti])
        if inter.is_empty: continue
        alloc=inter if claimed is None else inter.difference(claimed)
        lm=float(alloc.length)
        if lm>1e-7:
            key=tracts.GEOID.iloc[ti]; code=row.MTFCC
            tract_lengths[key]=tract_lengths.get(key,0.0)+lm
            d=tract_code_lengths.setdefault(key,{})
            d[code]=d.get(code,0.0)+lm
            tract_piece_count[key]=tract_piece_count.get(key,0)+1
            sumlen+=lm
        claimed=inter if claimed is None else shapely.union(claimed,inter)
    allocated+=sumlen
    unallocated+=max(0.0,float(geom.length)-sumlen)
# summary by tract; all categories, meters -> kilometers and miles
base=tracts_ll[['GEOID','NAME','ALAND','AWATER']].copy().sort_values('GEOID')
all_codes=sorted(core|extended|other)
for code in all_codes: base[f'{code}_km']=base.GEOID.map(lambda g:tract_code_lengths.get(g,{}).get(code,0.0)/1000)
base['recommended_road_km']=base.GEOID.map(lambda g:sum(tract_code_lengths.get(g,{}).get(x,0.0) for x in core)/1000)
base['recommended_road_mi']=base.recommended_road_km/1.609344
base['extended_vehicular_km']=base.GEOID.map(lambda g:sum(tract_code_lengths.get(g,{}).get(x,0.0) for x in extended)/1000)
base['nonmotorized_km']=base.GEOID.map(lambda g:sum(tract_code_lengths.get(g,{}).get(x,0.0) for x in other)/1000)
base['all_selected_linework_km']=base.recommended_road_km+base.extended_vehicular_km+base.nonmotorized_km
# save with practical precision
csv=os.path.join(out,'tract_road_accounts.csv'); base.to_csv(csv,index=False,float_format='%.6f')
# Independent geodesic check of county-clipped core geometries; transform after clipping, then ellipsoidal length on EPSG:4326.
sp_ll=spatial_core.to_crs(4326)
geod=CRS.from_epsg(4326).get_geod()
geod_total=sum(geod.geometry_length(g) for g in sp_ll.geometry)
# Other totals for recommendation context
county_ext=float(clip[clip.MTFCC.isin(extended)].len_m.sum())
county_other=float(clip[clip.MTFCC.isin(other)].len_m.sum())
# exact duplicate geometry count among spatial core records
geom_wkb=spatial_core.geometry.to_wkb(hex=True)
exact_dup_records=int(geom_wkb.duplicated(keep=False).sum())
# compare raw union-free record sum versus geometric unique centerline coverage (diagnostic only)
unique_line_m=float(shapely.union_all(spatial_core.geometry.array).length)
# county/tract geometry coverage facts
tract_union=tracts.geometry.union_all(); county_area=cu.area
tract_coverage=float(tract_union.intersection(cu).area/county_area)
# reconciliation estimates km/mi
M=1609.344
recs=[]
def add(label,method,m,feature_count,scope,comment): recs.append({'estimate':label,'method':method,'scope':scope,'feature_count':feature_count,'length_km':m/1000,'length_mi':m/M,'difference_vs_recommended_county_km':np.nan,'difference_vs_recommended_county_pct':np.nan,'notes':comment})
add('Recommended county spatial clip','Planar line length in EPSG:32610; intersect statewide records with King County polygon',county_core_m,len(spatial_core),'Core road MTFCC set','Primary countywide estimate; source records counted as supplied, including carriageways.')
add('Tract aggregation (exclusive assignment)','Same clipped core features intersected with tracts; shared-boundary linework allocated once by lowest GEOID',allocated,len(spatial_core),'Core road MTFCC set','Independent aggregation; compare with county spatial clip; unassigned length reported in validation.')
add('County-geoid tagged, untrimmed','Planar sum of full county_geoid=53033 feature geometries',coded_full,len(coded_core),'Core road MTFCC set','Independent attribute-based estimate; includes any feature portions outside county boundary.')
add('County-geoid tagged, boundary clipped','county_geoid=53033 features intersected with King County polygon',coded_clipped_m,len(coded_clip),'Core road MTFCC set','Separates boundary attribution from county geometry clipping.')
add('Ellipsoidal geodesic check','Geodesic length on WGS84 after county clipping',geod_total,len(spatial_core),'Core road MTFCC set','Independent distance method; compare planar and geodesic totals.')
add('All selected linework, spatial clip','Planar sum, all selected MTFCC including vehicular ancillary and nonmotorized paths',county_core_m+county_ext+county_other,len(clip),'Core + ancillary + path categories','Not recommended as a headline road total; includes non-road path codes.')
for x in recs:
 x['difference_vs_recommended_county_km']=x['length_km']-county_core_m/1000
 x['difference_vs_recommended_county_pct']=100*(x['length_km']-county_core_m/1000)/(county_core_m/1000)
recdf=pd.DataFrame(recs); recdf.to_csv(os.path.join(out,'length_reconciliation.csv'),index=False,float_format='%.6f')
# diagnostics output
print('outputs',csv,os.path.getsize(csv)); print('rows tract',len(base),'rows rec',len(recdf))
print('core km/mi',county_core_m/1000,county_core_m/M,'tract',allocated/1000,allocated/M,'delta m',allocated-county_core_m,'unalloc',unallocated,'codes',county_core_by.div(1000).to_dict())
print('county tag full/clipped km',coded_full/1000,coded_clipped_m/1000,'geodesic km',geod_total/1000,'unique geom km',unique_line_m/1000,'duplicate exact rows',exact_dup_records)
print('extended other km',county_ext/1000,county_other/1000,'tract coverage',tract_coverage,'paircount',pairs.shape[1])
print(recdf[['estimate','length_km','difference_vs_recommended_county_pct']].to_string(index=False))