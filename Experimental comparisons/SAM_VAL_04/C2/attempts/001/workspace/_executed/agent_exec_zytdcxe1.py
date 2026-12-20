import pandas as pd, pathlib, os
W=pathlib.Path(os.environ['AGENT_WORKSPACE']); D=pathlib.Path(os.environ['AGENT_DATA_DIR'])
r=pd.read_csv(W/'results.csv',dtype={'geodesic_nearest_hospital_ids':'string'})
h=pd.read_csv(D/'hospitals.csv',dtype={'hospital_id':'string'})
ids=set('|'.join(r.geodesic_nearest_hospital_ids.astype(str)).split('|'))
print('nearest unique hospitals',len(ids))
sel=h[h.hospital_id.isin(ids)]
print('state county status distribution',sel.groupby(['state','county','status']).size().to_dict())
print('max diff rows')
print(r.nlargest(3,'absolute_distance_difference_km')[['GEOID','projected_distance_km','geodesic_distance_km','absolute_distance_difference_km','geodesic_nearest_hospital_ids']].to_string(index=False))
print('largest distance row',r.loc[r.geodesic_distance_km.idxmax(),['GEOID','geodesic_distance_km','geodesic_nearest_hospital_ids']].to_dict())