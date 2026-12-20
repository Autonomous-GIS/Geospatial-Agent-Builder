import os,geopandas as gpd,pandas as pd,numpy as np
D=os.environ['AGENT_DATA_DIR']
for b in ['brooklyn','queens']:
 s=gpd.read_file(f'{D}/schools_{b}.gpkg'); n=gpd.read_file(f'{D}/nta_population_{b}.gpkg')
 a=gpd.sjoin(s,n[['nta2020','ntaname','total_population_estimate','geometry']],how='left',predicate='within')
 c=a.groupby('nta2020').size()
 n['school_records']=n.nta2020.map(c).fillna(0).astype(int)
 popvalid=n.total_population_estimate.notna() & (n.total_population_estimate>0)
 total_pop=n.total_population_estimate.sum(); total_school=len(s)
 rate=total_school/total_pop*1e4
 n['per10k']=n.school_records/n.total_population_estimate*1e4
 n['ratio']=n.per10k/rate
 print('\n',b,'valid NTAs',popvalid.sum(),'invalid/missing pop',(~popvalid).sum(),'records in missing-pop areas',n.loc[~popvalid,'school_records'].sum(),'valid-pop records',n.loc[popvalid,'school_records'].sum())
 x=n.loc[popvalid]
 print('per10k mean unweighted',x.per10k.mean(),'median',x.per10k.median(),'p25/75',x.per10k.quantile(.25),x.per10k.quantile(.75))
 print('ratio<.5',int((x.ratio<.5).sum()),'0.5-0.8',int(((x.ratio>=.5)&(x.ratio<.8)).sum()),'0.8-1.2',int(((x.ratio>=.8)&(x.ratio<=1.2)).sum()),'>1.2',int((x.ratio>1.2).sum()),'zero record inhabited',int((x.school_records==0).sum()))
 print('highest ratio')
 print(x.nlargest(6,'ratio')[['ntaname','school_records','total_population_estimate','per10k','ratio']].round(2).to_string(index=False))
 print('lowest >0 pop')
 print(x.nsmallest(6,'ratio')[['ntaname','school_records','total_population_estimate','per10k','ratio']].round(2).to_string(index=False))
 # coordinate grouping specifics
 gp=s.groupby(['Longitude','Latitude'])
 sizes=gp.size(); col=gp.filter(lambda x:len(x)>1)
 print('unique coords',len(sizes),'groups>1',int((sizes>1).sum()),'records in groups',int(sizes[sizes>1].sum()),'max pile',int(sizes.max()),'ATS duplicate',s.ATS.duplicated().sum(),'Building_C unique',s.Building_C.nunique(),'Location_C unique',s.Location_C.nunique())
 print('collocated group examples')
 gr=gp.size().rename('n').reset_index().query('n>1').sort_values('n',ascending=False).head(8)
 for _,r in gr.iterrows():
  g=s[(s.Longitude==r.Longitude)&(s.Latitude==r.Latitude)]
  print(int(r.n),g[['Name','ATS','Building_C','Location_C']].head(4).to_dict('records'))