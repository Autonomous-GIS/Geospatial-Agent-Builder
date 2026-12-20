import os,geopandas as gpd,pandas as pd,numpy as np
D=os.environ['AGENT_DATA_DIR']
for b in ['brooklyn','queens']:
 s=gpd.read_file(f'{D}/schools_{b}.gpkg'); n=gpd.read_file(f'{D}/nta_population_{b}.gpkg')
 sj=gpd.sjoin(s,n[['nta2020','geometry']],predicate='within')
 n['records']=n.nta2020.map(sj.groupby('nta2020').size()).fillna(0).astype(int)
 ok=n.total_population_estimate.notna()&(n.total_population_estimate>0)
 rate=len(s)/n.total_population_estimate.sum()*1e4
 x=n[ok].copy(); x['per10k']=x.records/x.total_population_estimate*1e4; x['ratio']=x.per10k/rate
 groups=s.groupby(['Longitude','Latitude']).size()
 print(b, {'pop_valid_ntas':int(ok.sum()),'unknown_ntas':int((~ok).sum()),'unknown_records':int(n.loc[~ok,'records'].sum()),'mean_borough_rate':round(rate,2),'zero_count_among_valid':int((x.records==0).sum()),'ratio_lt_half':int((x.ratio<.5).sum()),'ratio_half_to_0.8':int(((x.ratio>=.5)&(x.ratio<.8)).sum()),'ratio_0.8_1.2':int(((x.ratio>=.8)&(x.ratio<=1.2)).sum()),'ratio_gt_1.2':int((x.ratio>1.2).sum()),'ratio max':round(x.ratio.max(),2),'ratio min_positive':round(x.loc[x.records>0,'ratio'].min(),2),'unique_xy':int(len(groups)),'multi_xy_groups':int((groups>1).sum()),'records_multi_xy':int(groups[groups>1].sum()),'max_same_xy':int(groups.max()),'buildcode_unique':int(s.Building_C.nunique()),'ATS_duplicate':int(s.ATS.duplicated().sum())})
 print('high local')
 print(x.nlargest(5,'per10k')[['ntaname','records','total_population_estimate','per10k','ratio']].round(2).to_dict('records'))
 print('low highest pop')
 print(x.nsmallest(5,'per10k')[['ntaname','records','total_population_estimate','per10k','ratio']].round(2).to_dict('records'))
