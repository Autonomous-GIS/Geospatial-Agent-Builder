import geopandas as gpd,os,pandas as pd,numpy as np
D=os.environ['AGENT_DATA_DIR']
for b in ['brooklyn','queens']:
 s=gpd.read_file(os.path.join(D,f'schools_{b}.gpkg'));n=gpd.read_file(os.path.join(D,f'nta_population_{b}.gpkg'))
 j=gpd.sjoin(s,n[['nta2020','geometry']],predicate='within',how='left')
 c=j.groupby('nta2020').size(); n['count']=n.nta2020.map(c).fillna(0).astype(int)
 valid=n.total_population_estimate.notna()
 print(b,'valid rows',valid.sum(),'pop',n.loc[valid,'total_population_estimate'].sum(),'records same valid nta',n.loc[valid,'count'].sum(),'weighted rate',n.loc[valid,'count'].sum()/n.loc[valid,'total_population_estimate'].sum()*10000,'median valid NTA rate', (n.loc[valid,'count']/n.loc[valid,'total_population_estimate']*10000).median())