import pandas as pd, os
f=os.environ['AGENT_WORKSPACE']+'/bronx_allocation_neighborhood_comparison.csv'; d=pd.read_csv(f)
d['delta']=d.equal_minus_population_units
print(d[d.estimated_residents>0].sort_values('delta',ascending=False)[['nta2020','ntaname','estimated_residents','older_adult_share_pct','school_record_count','units_population_proportional','units_equal_per_NTA','delta']].head(6).round(1).to_string(index=False))
print('\nlosses')
print(d.sort_values('delta')[['nta2020','ntaname','estimated_residents','older_adult_share_pct','school_record_count','units_population_proportional','units_equal_per_NTA','delta']].head(6).round(1).to_string(index=False))
print('\nzero pop list')
print(d[d.estimated_residents==0][['nta2020','ntaname','school_record_count','units_population_proportional','units_equal_per_NTA']].to_string(index=False))