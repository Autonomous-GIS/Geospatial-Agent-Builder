import os, pandas as pd, json, numpy as np
W=os.environ['AGENT_WORKSPACE']; p=W+'/county_indicators.csv'; d=pd.read_csv(p)
print(d.columns.tolist()); print('rows',len(d),'csv sample',d.head(3).to_dict('records'))
print('top/bottom precise:')
for m in ['road_length_all_mapped_km','vehicle_road_km_per_100_km2','vehicle_road_km_per_1000_residents']:
 print(m,'lowest',d.nsmallest(5,m)[['NAME',m,m+'_low_rank']].to_dict('records'),'highest',d.nlargest(3,m)[['NAME',m]].to_dict('records'))
print('nonwater vs gross differences',((d.vehicle_road_km_per_100_km2_nonwater/d.vehicle_road_km_per_100_km2-1)*100).describe().to_dict())
