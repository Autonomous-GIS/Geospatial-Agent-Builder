import os,pathlib,json,pandas as pd
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
d=json.loads((w/'analysis_diagnostics.json').read_text())
print('subset',d['road_subset_bbox_records'],'eligible',d['eligible_MTFCC'],'excluded',d['excluded_MTFCC_present'],'synthetic',d['synthetic_check'])
for x in d['records']:
 print(x['hospital_id'],x['radius_m'],'len',x['road_length_m'],'density',x['road_density_km_per_km2'],'feat',x['road_features_intersecting'],'dupextra',x['exact_duplicate_geometry_records_intersecting'],'all',x['all_MTFCC_length_m_sensitivity'],'excluded',x['excluded_class_features_intersecting'])
print(pd.read_csv(w/'results.csv').to_string(index=False))