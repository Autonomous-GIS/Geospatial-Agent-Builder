import geopandas as gpd,os,pandas as pd
D=os.environ['AGENT_DATA_DIR']
for b in ['brooklyn','queens']:
 s=gpd.read_file(os.path.join(D,f'schools_{b}.gpkg')); n=gpd.read_file(os.path.join(D,f'nta_population_{b}.gpkg'))
 j=gpd.sjoin(s,n[['nta2020','geometry']],predicate='within',how='left')
 cc=j.groupby('nta2020').size(); n['count']=n.nta2020.map(cc).fillna(0).astype(int)
 print(b, 'records in null-pop NTAs',n.loc[n.total_population_estimate.isna(),'count'].sum(),n.loc[n.total_population_estimate.isna() & (n['count']>0),['ntaname','count']].to_dict('records'))