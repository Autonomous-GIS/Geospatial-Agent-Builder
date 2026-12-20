import os, geopandas as gpd, pandas as pd, numpy as np, shapely, time
from shapely.geometry import LineString, MultiLineString
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
county0=gpd.read_file(os.path.join(D,'counties.geojson'))
county0=county0[county0.GEOID.astype(str)=='42027'].to_crs('EPSG:4326')
tracts=gpd.read_file(os.path.join(D,'tracts_pa.gpkg'),where="COUNTYFP = '027'")
# Ensure county membership correct; select exact county tracts
tracts=tracts[(tracts.STATEFP=='42')&(tracts.COUNTYFP=='027')].copy()
roads0=gpd.read_file(os.path.join(D,'roads_pa.gpkg'),bbox=tuple(county0.total_bounds))
# Census TIGER MTFCC S1* classes: all road/street/path feature classes in provided source
roads0=roads0[roads0.MTFCC.fillna('').str.startswith('S1')].copy()
work='EPSG:26918' # UTM 18N, appropriate for Centre County (small local distortion)
county=county0.to_crs(work).geometry.union_all()
tracts=tracts.to_crs(work).reset_index(drop=True)
tract_geoms=list(tracts.geometry)
roads=roads0.to_crs(work).reset_index(drop=True)
# Clip source features to county boundary and retain original input row as stable provenance ID
roads['src_idx']=np.arange(len(roads))
roads['geom_county']=roads.geometry.map(lambda g: g.intersection(county) if g is not None else None)
roads=roads[roads.geom_county.map(lambda g: g is not None and not g.is_empty and g.length>0)].copy().reset_index(drop=True)
# use clipped geometry; ignore any non-linear residue (county polygon boundary should not generate area)
roads['geometry']=roads.geom_county
roads=gpd.GeoDataFrame(roads.drop(columns='geom_county'),geometry='geometry',crs=work)
# lengths and geometry quality
roads['len_m']=roads.geometry.length
# Overlap lengths per road and tract, using tract spatial index
sidx=tracts.sindex
pairs=[]
for i, geom in enumerate(roads.geometry):
    if geom is None or geom.is_empty: continue
    for j in sidx.query(geom, predicate='intersects'):
        inter=geom.intersection(tract_geoms[int(j)])
        L=inter.length if not inter.is_empty else 0.0
        if L>1e-7:
            pairs.append((i,int(j),L))
intersections=pd.DataFrame(pairs,columns=['road_i','tract_i','overlap_m'])
# Methods: exact in-tract clipped geometry lengths; assign whole county-clipped source feature by line midpoint; max overlap tract
clip=intersections.groupby('tract_i').overlap_m.sum().reindex(range(len(tracts)),fill_value=0).to_numpy()
mid=[]; maxov=[]
for i,row in roads.iterrows():
    cand=intersections[intersections.road_i==i]
    if cand.empty: continue
    # Shapely linear midpoint: half length along linework, within/on a tract in normal cases
    pt=row.geometry.interpolate(row.len_m/2)
    contained=[int(j) for j in sidx.query(pt, predicate='intersects')]
    if contained:
        # if boundary ambiguity: largest overlap, then GEOID tie-break
        midj=sorted(contained,key=lambda j:(-float(cand.loc[cand.tract_i==j,'overlap_m'].sum()),str(tracts.iloc[j].GEOID)))[0]
    else:
        midj=int(cand.sort_values(['overlap_m'],ascending=False).iloc[0].tract_i)
    mid.append((midj,float(row.len_m)))
    mx=cand.sort_values(['overlap_m'],ascending=False).iloc[0]
    # stable tie-break sorted GEOID among exact ties
    best=cand[cand.overlap_m >= cand.overlap_m.max()-1e-8].copy()
    mxj=int(best.assign(gid=best.tract_i.map(lambda j:str(tracts.iloc[int(j)].GEOID))).sort_values('gid').iloc[0].tract_i)
    maxov.append((mxj,float(row.len_m)))
def agg(assign):
    out=np.zeros(len(tracts))
    for j,L in assign: out[j]+=L
    return out
midv=agg(mid); maxv=agg(maxov)
# CSV results km and deltas vs clip baseline
out=tracts[['GEOID','NAMELSAD']].copy().rename(columns={'GEOID':'tract_geoid','NAMELSAD':'tract_name'})
out['road_length_clipped_km']=clip/1000
out['road_length_midpoint_km']=midv/1000
out['road_length_max_overlap_km']=maxv/1000
out['midpoint_minus_clipped_km']=(midv-clip)/1000
out['max_overlap_minus_clipped_km']=(maxv-clip)/1000
out['midpoint_pct_vs_clipped']=np.where(clip>0,(midv/clip-1)*100,np.nan)
out['max_overlap_pct_vs_clipped']=np.where(clip>0,(maxv/clip-1)*100,np.nan)
out=out.sort_values('tract_geoid').reset_index(drop=True)
csv=os.path.join(W,'tract_road_method_comparison.csv');out.to_csv(csv,index=False,float_format='%.6f')
# QC stats
print('tracts',len(tracts),'roads input bbox/all S1',len(roads0),'county clipped positive',len(roads),'intersections',len(intersections))
print('sum km clip midpoint max',round(clip.sum()/1000,3),round(midv.sum()/1000,3),round(maxv.sum()/1000,3),'county geom',round(roads.len_m.sum()/1000,3))
print('difference clipped vs county length m',clip.sum()-roads.len_m.sum())
print('unique source linearid',roads.LINEARID.nunique(),'duplicated ids',roads.LINEARID.duplicated().sum())
print('invalid',(~roads.geometry.is_valid).sum(),'null/empty',roads.geometry.isna().sum(),roads.geometry.is_empty.sum())
print('max pct differences',out.midpoint_pct_vs_clipped.abs().max(),out.max_overlap_pct_vs_clipped.abs().max())
print(out.head(3).to_string(index=False))