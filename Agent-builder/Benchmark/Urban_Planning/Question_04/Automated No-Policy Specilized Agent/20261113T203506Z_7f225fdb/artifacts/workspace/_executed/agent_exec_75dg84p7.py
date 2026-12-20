import os,geopandas as gpd,pandas as pd,numpy as np,json
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']); D=Path(os.environ['AGENT_DATA_DIR'])
a=gpd.read_file(D/'bronx_housing_population_allocated.gpkg')
bronx=a[a.nta2020.str.startswith('BX')].copy().sort_values('nta2020').reset_index(drop=True)
T=12000; pop_total=bronx.estimated_residents.sum()
bronx['source_population_allocation_units']=bronx.hypothetical_new_units
bronx['hypothetical_new_units']=T*bronx.estimated_residents/pop_total
bronx['corrected_integer_units']=np.floor(bronx.hypothetical_new_units).astype(int)
remaining=T-int(bronx.corrected_integer_units.sum())
bronx['_frac']=bronx.hypothetical_new_units-np.floor(bronx.hypothetical_new_units)
idx=sorted(range(len(bronx)),key=lambda i:(-bronx['_frac'].iloc[i],bronx.nta2020.iloc[i]))[:remaining]
bronx.loc[idx,'corrected_integer_units']+=1
bronx=bronx.drop(columns='_frac')
bronx['allocation_rule']='Bronx-only population proportional; 2024 ACS estimated residents; total 12,000'
bronx['borough_scope']='Bronx (BX NTAs only)'
gpkg=W/'bronx_housing_population_allocation_corrected.gpkg'; csv=W/'bronx_housing_population_allocation_corrected.csv'
bronx.to_file(gpkg,layer='bronx_population_12000_corrected',driver='GPKG',index=False)
bronx.drop(columns='geometry').to_csv(csv,index=False)
# round-trip validation
out=gpd.read_file(gpkg,layer='bronx_population_12000_corrected')
rawsum=float(out.hypothetical_new_units.sum()); intsum=int(out.corrected_integer_units.sum())
state_path=W/'skill_task_state.json'; s=json.loads(state_path.read_text())
s['artifacts']=[str(gpkg),str(csv)]
s['verified_evidence'].update({'corrected_feature_count':len(out),'corrected_raw_fractional_sum':rawsum,'corrected_integer_sum':intsum,'BX_population_denominator':int(out.estimated_residents.sum()),'corrected_raw_first_values':out[['nta2020','hypothetical_new_units','corrected_integer_units']].head(3).to_dict('records')})
s['validation_gates'].update({'scenario_total_exact_fractional_within_1e-8':bool(np.isclose(rawsum,12000,rtol=0,atol=1e-8)),'integer_total':intsum==12000,'only_BX_rows':bool(out.nta2020.str.startswith('BX').all()),'unique_NTA':bool(out.nta2020.is_unique),'all_geometries_valid':bool(out.geometry.is_valid.all()),'pop_based_zero_population_zero_units':bool((out.loc[out.estimated_residents==0,'corrected_integer_units']==0).all()),'roundtrip_feature_count':len(out)==49})
s['next_action']='Provide findings and corrected artifact links; distinguish the 1.2x arithmetic discrepancy from the Queens geography scope mismatch.'
state_path.write_text(json.dumps(s,indent=2))
print('sum float',rawsum,'integer',intsum,'passes',s['validation_gates']);print('save paths',gpkg,csv);print('distribution sample',out[['nta2020','estimated_residents','source_population_allocation_units','hypothetical_new_units','corrected_integer_units']].head(5).to_string(index=False));print('geo counts',len(out),out.nta2020.iloc[-1], 'QC nonBX in original',a[~a.nta2020.str.startswith('BX')][['nta2020','estimated_residents','hypothetical_new_units']].to_dict('records'))