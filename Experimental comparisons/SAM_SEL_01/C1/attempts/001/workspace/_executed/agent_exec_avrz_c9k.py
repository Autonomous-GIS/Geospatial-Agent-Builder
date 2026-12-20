import os,json,pandas as pd
ws=os.environ['AGENT_WORKSPACE']
r=json.load(open(ws+'/king_spatial_pattern.json'))
df=pd.read_csv(ws+'/tract_spatial_context.csv')
print(r['primary_global_test']); print(r['sensitivity_global_test']); print(r['local_exploration']['pattern_counts'])
print(df.shape,df.columns.tolist(),df.analysis_status.value_counts().to_dict())
print(df.loc[df.analysis_status!='included',['GEOID','tract_name','poverty_universe_est','below_poverty_est','poverty_rate']].to_dict('records'))
print(df.loc[df.analysis_status=='included',['poverty_rate','local_moran_I','local_moran_p_sim_9999','local_moran_p_bh']].describe().to_string())