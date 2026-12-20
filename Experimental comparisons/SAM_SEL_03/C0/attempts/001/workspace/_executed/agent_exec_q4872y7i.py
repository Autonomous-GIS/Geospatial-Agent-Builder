import pandas as pd, os
r=pd.read_csv(os.path.join(os.environ['AGENT_WORKSPACE'],'results.csv'))
print(r.shape,r.columns.tolist())
print('tract count distribution',r.open_hospitals_in_tract.value_counts().sort_index().to_dict())
print('zero',sum(r.open_hospitals_in_tract==0),'flag',sum(r.no_internal_hospital_within_10km))
print('distance km quantiles',r.nearest_open_hospital_distance_km.quantile([0,.25,.5,.75,1]).to_dict())
print('flag examples\n',r[r.no_internal_hospital_within_10km].head(8).to_string(index=False))
print('zero >10',((r.open_hospitals_in_tract==0)&(r.nearest_open_hospital_distance_km>10)).sum())
print('inside >0',sum(r.open_hospitals_in_tract>0))