import os,geopandas as gpd,pandas as pd
D=os.environ['AGENT_DATA_DIR'];W=os.environ['AGENT_WORKSPACE']
for b in ['brooklyn','queens']:
 s=gpd.read_file(f'{D}/schools_{b}.gpkg');n=gpd.read_file(f'{D}/nta_population_{b}.gpkg');o=pd.read_csv(f'{W}/{b}_nta_school_population.csv')
 j=gpd.sjoin(s,n[['nta2020','geometry']],how='left',predicate='within'); c=j.groupby('nta2020').size()
 n['expected']=n.nta2020.map(c).fillna(0).astype(int)
 m=o.merge(n[['nta2020','ntaname','expected']],on='nta2020',suffixes=('_csv','_src'))
 print('\n',b,'rows',len(o),len(n),'sum csv',o.school_records.sum(),'sum exp',n.expected.sum(),'diff rows',m[m.school_records!=m.expected][['nta2020','ntaname_csv','school_records','expected']].to_string(index=False))
 print('sample',o[['nta2020','ntaname','school_records']].head(3).to_dict('records'))
