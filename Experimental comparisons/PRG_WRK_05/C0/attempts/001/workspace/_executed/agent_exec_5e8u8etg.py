import os,sys
sys.path.insert(0,os.environ['AGENT_WORKSPACE'])
import analysis
r=analysis.build_analysis(); print(r.shape); print(analysis.population_summary(r)); print(r[r.priority_flag].to_string(index=False)); print(r[['poverty_rate','nearest_open_hospital_km']].describe()); print(r.iloc[0].to_dict())