import pandas as pd, os
p=os.environ['AGENT_WORKSPACE']+'/hospital_road_context.csv'; d=pd.read_csv(p)
print('rows',len(d),'duplicate ids',d.hospital_id.duplicated().sum(),'nulls',d.isna().sum().to_dict())
for c in ['road_length_km_1km','road_length_km_5km','road_density_km_per_km2_1km','road_density_km_per_km2_5km']:
 print(c,'mean',d[c].mean(),'median',d[c].median(),'min',d.loc[d[c].idxmin(),['hospital_id',c]].to_dict(),'max',d.loc[d[c].idxmax(),['hospital_id',c]].to_dict())
print('ratio mean lengths',d.road_length_km_5km.mean()/d.road_length_km_1km.mean(),'density ratio',d.road_density_km_per_km2_5km.mean()/d.road_density_km_per_km2_1km.mean())
print(d.columns.tolist())