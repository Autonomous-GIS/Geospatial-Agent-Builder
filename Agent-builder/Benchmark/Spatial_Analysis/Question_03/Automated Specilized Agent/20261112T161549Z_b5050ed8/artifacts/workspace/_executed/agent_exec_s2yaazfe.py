import os,json,geopandas as gpd,pandas as pd,numpy as np
D=os.environ['AGENT_DATA_DIR'];W=os.environ['AGENT_WORKSPACE']
for b in ['brooklyn','queens']:
 s=gpd.read_file(f'{D}/schools_{b}.gpkg');n=gpd.read_file(f'{D}/nta_population_{b}.gpkg');o=pd.read_csv(f'{W}/{b}_nta_school_population.csv')
 lon=np.array([p.x for p in s.geometry]);lat=np.array([p.y for p in s.geometry]); assert np.allclose(lon,s.Longitude) and np.allclose(lat,s.Latitude)
 j=gpd.sjoin(s,n[['nta2020','geometry']],how='left',predicate='within');c=j.groupby('nta2020').size().rename('expected')
 exp=n[['nta2020']].merge(c,on='nta2020',how='left').fillna({'expected':0}); m=o[['nta2020','school_records']].merge(exp,on='nta2020')
 assert len(j)==len(s) and j.index.is_unique and (m.school_records.astype(int)==m.expected.astype(int)).all()
 valid=n.total_population_estimate.notna()&(n.total_population_estimate>0)
 matched=int(exp.expected.sum())
 matched_valid=int(exp.merge(n[['nta2020','total_population_estimate']],on='nta2020').loc[valid.values,'expected'].sum())
 pop=int(n.loc[valid,'total_population_estimate'].sum())
 rate=matched_valid/pop*10000
 print(b,{'source_points':len(s),'join_rows':len(j),'all_rows_accounted_for':int(m.school_records.sum()),'counts_match_csv':True,'NTA_with_valid_population':int(valid.sum()),'population_matched_records':matched_valid,'population_sum':pop,'borough_matched_rate':rate,'coordinate_attributes_match_geometry':True,'ATS_unique':bool(s.ATS.is_unique)})
print(json.load(open(D+'/nta_population_brooklyn.gpkg.metadata.json')))
