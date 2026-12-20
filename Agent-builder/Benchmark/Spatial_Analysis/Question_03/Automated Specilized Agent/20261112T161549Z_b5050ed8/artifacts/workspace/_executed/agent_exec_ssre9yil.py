import os, geopandas as gpd, pandas as pd, numpy as np, json
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
records=[]; allrows=[]
for borough in ['brooklyn','queens']:
 s=gpd.read_file(f'{D}/schools_{borough}.gpkg'); n=gpd.read_file(f'{D}/nta_population_{borough}.gpkg')
 print('\n',borough,'CRS',s.crs,n.crs,'invalid',int((~n.is_valid).sum()),'null pop',int(n.total_population_estimate.isna().sum()), 'zero pop',int((n.total_population_estimate<=0).sum()))
 # geometric relationship checks
 sj=gpd.sjoin(s,n[['nta2020','ntaname','total_population_estimate','geometry']],how='left',predicate='within')
 print('within assignments',sj.nta2020.notna().sum(),'unassigned',sj.nta2020.isna().sum(),'multiples',sj.index.value_counts().gt(1).sum())
 inter=gpd.sjoin(s,n[['nta2020','geometry']],how='left',predicate='intersects')
 print('intersects matches',inter.nta2020.notna().sum(),'multiple intersects features',inter.index.value_counts().gt(1).sum())
 # aggregate within; include zero
 counts=sj.dropna(subset=['nta2020']).groupby('nta2020').size()
 n=n.copy(); n['school_records']=n.nta2020.map(counts).fillna(0).astype(int)
 n['records_per_10000']=n.school_records/n.total_population_estimate*10000
 total_pop=n.total_population_estimate.sum(); totrec=len(s)
 n['pop_share_pct']=n.total_population_estimate/total_pop*100
 n['record_share_pct']=n.school_records/totrec*100
 n['record_to_pop_share_ratio']=n.record_share_pct/n.pop_share_pct
 print('total',totrec,'pop',int(total_pop),'rate per 10k',totrec/total_pop*10000,'NTAs zero',int((n.school_records==0).sum()))
 print('co-located exact groups >1',int(s.groupby(['Longitude','Latitude']).size().gt(1).sum()), 'records in collocated groups',int(s.groupby(['Longitude','Latitude']).size().loc[lambda x:x>1].sum()))
 # top neighborhoods
 print('top records')
 print(n.nlargest(8,'school_records')[['ntaname','school_records','total_population_estimate','records_per_10000','record_to_pop_share_ratio']].round(2).to_string(index=False))
 print('top/low rate')
 print(n.nlargest(5,'records_per_10000')[['ntaname','school_records','total_population_estimate','records_per_10000']].round(2).to_string(index=False))
 print(n.nsmallest(5,'records_per_10000')[['ntaname','school_records','total_population_estimate','records_per_10000']].round(2).to_string(index=False))
 # note data
 s['borough']=borough
 allrows.append((s,n,sj))
