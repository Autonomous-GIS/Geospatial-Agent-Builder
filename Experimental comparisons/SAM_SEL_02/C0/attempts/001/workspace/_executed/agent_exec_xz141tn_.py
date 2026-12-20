import pandas as pd, os
acs=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'acs_pa.csv'),dtype={'GEOID':str,'state':str,'county':str,'tract':str})
print('shape',acs.shape,'centre',acs[acs.county.str.zfill(3)=='027'].shape)
print(acs[acs.county.str.zfill(3)=='027'][['NAME','GEOID','total_population_est']].head(30).to_string(index=False))
