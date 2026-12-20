import pandas as pd, os
h=pd.read_csv(os.environ['AGENT_WORKSPACE']+'/map_data.csv')
print(h[['map_label','hospital_id','beds','latitude','longitude','x_utm12_m','y_utm12_m']].to_string(index=False))
