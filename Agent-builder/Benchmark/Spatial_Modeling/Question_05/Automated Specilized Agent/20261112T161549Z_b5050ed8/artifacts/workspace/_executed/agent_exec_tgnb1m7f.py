import pandas as pd, os, numpy as np
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_model_validation.csv');d=pd.read_csv(p)
e=d.candidate_prediction_ug_m3-d.observed_ug_m3
print('positive',int((e>0).sum()),'negative',int((e<0).sum()),'abs <=1',int((e.abs()<=1).sum()),'obs range',d.observed_ug_m3.min(),d.observed_ug_m3.max(),'pred range',d.candidate_prediction_ug_m3.min(),d.candidate_prediction_ug_m3.max())