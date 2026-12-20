import os,json,pandas as pd
ws=os.environ['AGENT_WORKSPACE']; p=os.path.join(ws,'bronx_neighborhood_allocation_comparison.csv')
d=pd.read_csv(p)
print('exists rows columns',os.path.exists(p),d.shape,list(d.columns))
print('missing shares',d.older_adult_share_pct.isna().sum(),'missing counts',d.isna().sum().to_dict())
print('head rows',d.loc[d.ntaname.isin(['Mott Haven-Port Morris','Concourse-Concourse Village','Soundview-Bruckner-Bronx River','Riverdale-Spuyten Duyvil','Bronx Park','Yankee Stadium-Macombs Dam Park']),['nta2020','ntaname','estimated_residents','older_adult_share_pct','school_record_count','distinct_building_codes','pop_units','equal_units','delta_equal_minus_pop']].round(2).to_dict('records'))
s=json.load(open(os.path.join(ws,'skill_task_state.json')))
print('state',s['next_action'],'CSV file size',os.path.getsize(p))