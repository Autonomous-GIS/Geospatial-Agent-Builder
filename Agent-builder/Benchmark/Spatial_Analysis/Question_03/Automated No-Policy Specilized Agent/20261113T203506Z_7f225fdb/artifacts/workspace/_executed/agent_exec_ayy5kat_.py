import os,geopandas as gpd,pandas as pd
D=os.environ['AGENT_DATA_DIR']
for b in ['brooklyn','queens']:
 s=gpd.read_file(os.path.join(D,f'schools_{b}.gpkg'))
 print(b,'rows',len(s),'missing geometry',s.geometry.isna().sum(),'empty',s.geometry.is_empty.sum(),'unique point coords',s.geometry.apply(lambda g:(g.x,g.y) if g and not g.is_empty else None).nunique(),'unique ATS',s.ATS.nunique(),'duplicate ATS',s.ATS.duplicated().sum())
 print('top same location',s.assign(x=s.geometry.x,y=s.geometry.y).groupby(['x','y']).agg(n=('ATS','size'), ats=('ATS','|'.join), names=('Name','|'.join)).query('n>1').sort_values('n',ascending=False).head(12).to_string())
 print('extent',s.total_bounds)
 n=gpd.read_file(os.path.join(D,f'nta_population_{b}.gpkg'))
 print('population sum',n.total_population_estimate.sum(),'NTA',len(n),'nulls',n.total_population_estimate.isna().sum())
