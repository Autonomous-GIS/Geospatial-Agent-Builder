import os,geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
for b in ['brooklyn','queens']:
 s=gpd.read_file(os.path.join(D,f'schools_{b}.gpkg')); n=gpd.read_file(os.path.join(D,f'nta_population_{b}.gpkg'))
 print(b,'school invalid/empty',int((~s.geometry.is_valid).sum()),int(s.geometry.is_empty.sum()),'NTA invalid/empty',int((~n.geometry.is_valid).sum()),int(n.geometry.is_empty.sum()),'negative populations',int((n.total_population_estimate<0).sum()),'dup NTA',int(n.nta2020.duplicated().sum()),'null coordinates',int(s.geometry.isna().sum()))