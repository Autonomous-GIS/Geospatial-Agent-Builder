import pandas as pd,pathlib,os,numpy as np,json
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'tract_road_method_comparison.csv'; d=pd.read_csv(p,dtype={'GEOID':str})
print('rows',len(d),'unique geoid',d.GEOID.nunique(),'nan',int(d.isna().sum().sum()),'numeric negative non-delta',[(c,int((d[c]<-1e-10).sum())) for c in d.select_dtypes('number').columns if 'delta' not in c and c!='GEOID'])
for meth in ['delta_midpoint_full_feature_vs_unique_clipped_km','delta_largest_overlap_full_feature_vs_unique_clipped_km','delta_full_length_per_intersected_tract_vs_unique_clipped_km']:
 i=d[meth].abs().idxmax();print(meth,'max',d.loc[i,'GEOID'],d.loc[i,meth])
print('county reduction min,max',d.county_clip_reduction_vs_tract_only_km.min(),d.county_clip_reduction_vs_tract_only_km.max(),'negative rows',sum(d.county_clip_reduction_vs_tract_only_km<0))
print('county total reduction pct',100*d.county_clip_reduction_vs_tract_only_km.sum()/d.roads_tract_only_no_county_clip_km.sum())
print('naive total increase pct',100*(d.roads_full_length_per_intersected_tract_km.sum()/d.roads_unique_clipped_km.sum()-1))
print('boundary dup pct',100*d.shared_boundary_duplicate_removed_km.sum()/d.roads_unique_clipped_km.sum())
print('outside roads km pct source',137.46767472339423/6719.928091356641*100)
print('classes table placeholder')
