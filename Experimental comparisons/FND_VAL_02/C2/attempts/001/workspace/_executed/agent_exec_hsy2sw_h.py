import os, json, math, geopandas as gpd, pandas as pd, numpy as np, shapely
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
road_path=root/'roads_wa.gpkg'; county_path=root/'counties.geojson'
# Read only required source attributes, retaining the original source index as a row locator.
r=gpd.read_file(road_path,layer='roads',columns=['LINEARID','FULLNAME','RTTYP','MTFCC','state_code','county_geoid'])
source_pos=r.index.to_numpy()
sel=r['county_geoid'].eq('53033').to_numpy()
king_src=r.loc[sel].copy()
county=gpd.read_file(county_path,where="STATEFP = '53'").copy()
# Compute local length measures in UTM 10N; keep source geometries and raw attributes unchanged.
metric_crs='EPSG:32610'
lines=king_src.to_crs(metric_crs).geometry.to_numpy()
polys=county.to_crs(metric_crs).reset_index(drop=True)
pg=polys.geometry.to_numpy()
county_ids=polys['GEOID'].astype(str).to_numpy()
county_names=polys['NAME'].astype(str).to_numpy()
king_j=int(np.flatnonzero(county_ids=='53033')[0])
length_m=shapely.length(lines)
if np.any(length_m<=0): raise ValueError('Unexpected zero-length road geometry')
# Candidate county intersection measurements.
tree=shapely.STRtree(pg)
pairs=tree.query(lines,predicate='intersects')
li,ci=pairs
inter_lens=shapely.length(shapely.intersection(lines[li],pg[ci]))
by_county=np.zeros((len(lines),len(pg)),dtype='float64')
np.add.at(by_county,(li,ci),inter_lens)
union=shapely.union_all(pg)
covered_m=shapely.length(shapely.intersection(lines,union))
king_m=by_county[:,king_j]
other=by_county.copy(); other[:,king_j]=0.0
other_sum_m=other.sum(axis=1)
other_max_m=other.max(axis=1)
max_j=by_county.argmax(axis=1)
max_m=by_county[np.arange(len(lines)),max_j]
coverage_share=covered_m/length_m
king_share=king_m/length_m
primary_share=max_m/length_m
other_max_share=other_max_m/length_m
# Candidate list: county receives > 1 cm of line-intersection length.
county_lists=[]; candidate_n=[]; tied_n=[]
for i,row in enumerate(by_county):
    js=np.flatnonzero(row>0.01)
    county_lists.append('|'.join(county_ids[js].tolist()))
    candidate_n.append(len(js))
    tied_n.append(int(np.sum((max_m[i]-row)<=max(1.0,0.01*length_m[i]) & (row>0.01))) if False else 0)
# Tie count among material county intersections, within 1% of road length or 1m.
tie_tolerance=np.maximum(1.0,0.01*length_m)
tied_n=[int(np.sum((row>0.01)&((max_m[i]-row)<=tie_tolerance[i]))) for i,row in enumerate(by_county)]

statuses=[]
for i in range(len(lines)):
    if covered_m[i] <= 0.01:
        s='NO_REFERENCE_OVERLAP'
    elif (king_share[i] >= 0.99 and coverage_share[i] >= 0.99 and other_sum_m[i]/length_m[i] <= 0.01):
        s='KING_ALIGNED'
    elif other_max_m[i] > king_m[i] + max(1.0,0.01*length_m[i]):
        s='OTHER_COUNTY_DOMINANT'
    elif king_m[i] > 0.01:
        s='PARTIAL_KING_OVERLAP'
    else:
        s='NO_KING_OVERLAP'
    statuses.append(s)
# Build output, retaining original attributes and original lon/lat geometry as WKT.
out=king_src.drop(columns=['geometry']).copy()
out.insert(0,'source_row_index',king_src.index.to_numpy())
out['geometry_wkt']=king_src.geometry.to_wkt(rounding_precision=-1, trim=False).to_numpy()
out['road_length_m']=length_m
out['recorded_county_intersection_m']=king_m
out['recorded_county_length_share']=king_share
out['mapped_county_geoid']=np.where(max_m>0.01,county_ids[max_j],'')
out['mapped_county_name']=np.where(max_m>0.01,county_names[max_j],'')
out['mapped_county_intersection_m']=max_m
out['mapped_county_length_share']=primary_share
out['strongest_other_county_geoid']=np.where(other_max_m>0.01,county_ids[other.argmax(axis=1)],'')
out['strongest_other_county_name']=np.where(other_max_m>0.01,county_names[other.argmax(axis=1)],'')
out['strongest_other_county_intersection_m']=other_max_m
out['strongest_other_county_length_share']=other_max_share
out['all_other_county_intersection_sum_m']=other_sum_m
out['county_union_covered_m']=covered_m
out['county_union_covered_share']=coverage_share
out['outside_county_union_m']=np.maximum(0.0,length_m-covered_m)
out['intersected_county_geoids']=county_lists
out['intersected_county_count']=candidate_n
out['top_county_tie_count_1m_or_1pct']=tied_n
out['audit_status']=statuses
csv_path=ws/'road_boundary_audit.csv'
out.to_csv(csv_path,index=False)
# Summary statistics for note / state
status_counts=pd.Series(statuses).value_counts().to_dict()
summary={
 'rows':len(out), 'king_share_ge_99pct':int((king_share>=.99).sum()),'king_share_ge_50pct':int((king_share>=.5).sum()),'king_share_lt_50pct':int((king_share<.5).sum()),
 'no_king_overlap_le_0_01m':int((king_m<=.01).sum()), 'zero_reference_overlap_le_0_01m':int((covered_m<=.01).sum()),
 'county_union_coverage_lt_99pct':int((coverage_share<.99).sum()),'any_other_county_intersection_gt_0_01m':int((other_sum_m>.01).sum()),
 'multi_county_intersections_gt_1m_each':int(((by_county>1.0).sum(axis=1)>1).sum()),
 'status_counts':status_counts,'total_road_length_km':float(length_m.sum()/1000),
 'king_intersection_length_km':float(king_m.sum()/1000), 'pct_total_length_intersecting_king':float(king_m.sum()/length_m.sum()),
 'file_bytes':csv_path.stat().st_size,
}
print(json.dumps(summary,indent=2))
print('CSV',csv_path)
# Simple structural/readback validations.
back=pd.read_csv(csv_path)
assert len(back)==len(king_src)==66653
assert back['source_row_index'].is_unique and back['LINEARID'].is_unique
assert (back['county_geoid']=='53033').all()
assert back['geometry_wkt'].notna().all()
assert back['audit_status'].value_counts().to_dict()==status_counts
print('readback',len(back),'columns',len(back.columns),'status counts',back.audit_status.value_counts().to_dict())