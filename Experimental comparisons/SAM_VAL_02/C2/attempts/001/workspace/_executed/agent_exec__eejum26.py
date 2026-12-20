import os,pathlib,pandas as pd,json
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); p=ws/'tract_distance_sensitivity.csv'; r=pd.read_csv(p,dtype={'GEOID':str})
print(r.columns.tolist())
print(r[['GEOID','tract_name','centroid_distance_km','interior_delta_km_vs_centroid','census_internal_delta_km_vs_centroid','mic_pole_delta_km_vs_centroid','max_minus_min_distance_km']].head(2).to_string(index=False))
print('size',p.stat().st_size)
