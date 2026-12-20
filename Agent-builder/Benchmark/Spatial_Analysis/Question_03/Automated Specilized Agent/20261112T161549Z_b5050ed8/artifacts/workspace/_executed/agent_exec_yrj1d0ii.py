import os,geopandas as gpd,pandas as pd,numpy as np
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']; summaries=[]; tables=[]
for b in ['brooklyn','queens']:
 s=gpd.read_file(f'{D}/schools_{b}.gpkg'); n=gpd.read_file(f'{D}/nta_population_{b}.gpkg')
 j=gpd.sjoin(s,n[['nta2020','geometry']],how='left',predicate='within'); counts=j.groupby('nta2020').size()
 n['school_records']=n.nta2020.map(counts).fillna(0).astype(int)
 valid=n.total_population_estimate.notna()&(n.total_population_estimate>0)
 matched_records=int(n.loc[valid,'school_records'].sum()); pop=int(n.loc[valid,'total_population_estimate'].sum())
 base=matched_records/pop*10000
 n['records_per_10000']=np.nan; n.loc[valid,'records_per_10000']=n.loc[valid,'school_records']/n.loc[valid,'total_population_estimate']*10000
 n['relative_to_borough']=n.records_per_10000/base
 n['borough']=b.title()
 out=n[['borough','nta2020','ntaname','total_population_estimate','school_records','records_per_10000','relative_to_borough']]
 out.to_csv(f'{W}/{b}_nta_school_population.csv',index=False); tables.append(out)
 coords=s.groupby(['Longitude','Latitude']).size()
 summaries.append({'borough':b.title(),'all_school_records':len(s),'population_matched_records':matched_records,'valid_nta_population':pop,'matched_records_per_10000':base,'NTA_count':len(n),'NTA_with_population':int(valid.sum()),'records_in_missing_pop_NTAs':int(n.loc[~valid,'school_records'].sum()),'unique_coordinate_locations':len(coords),'multi_record_coordinate_groups':int((coords>1).sum()),'records_in_multi_record_groups':int(coords[coords>1].sum()),'max_records_at_one_coordinate':int(coords.max())})
pd.concat(tables,ignore_index=True).to_csv(f'{W}/brooklyn_queens_nta_school_population.csv',index=False)
pd.DataFrame(summaries).to_csv(f'{W}/borough_summary.csv',index=False)
print(summaries,'comparison',summaries[0]['matched_records_per_10000']/summaries[1]['matched_records_per_10000']-1)
# state update
p=f'{W}/skill_task_state.json'; st=__import__('json').load(open(p)); st['completed_operations'].append('Refined borough-wide per-capita comparison to use only school records located in NTAs with valid population denominators, aligning numerator and denominator support; regenerated table outputs.')
st['summary_numbers']=summaries
st['unresolved_assumptions'][3]='Population denominator is unavailable for some nonresidential park/cemetery/airport NTAs; 8 Brooklyn record rows lie there, none in Queens. Borough per-capita benchmarks therefore use only records assigned to NTAs with positive, valid population, matched to their population sum.'
st['next_action']='Deliver descriptive result and caveats; all spatial attribution and output checks complete.'
import json; json.dump(st,open(p,'w'),indent=2)
