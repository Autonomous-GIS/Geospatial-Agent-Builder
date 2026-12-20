import os,pandas as pd
r=pd.read_csv(os.path.join(os.environ['AGENT_WORKSPACE'],'results.csv'))
print(r.nearest_open_hospital_county.value_counts().head().to_dict()); print('hospital types count',r.nearest_open_hospital_type.value_counts().to_dict())
print(r.loc[r.nearest_open_straightline_miles>10,['GEOID','tract_name','population_est','nearest_open_straightline_miles','nearest_open_hospital_id','nearest_open_hospital_type']].to_string(index=False)); print('words note pending')