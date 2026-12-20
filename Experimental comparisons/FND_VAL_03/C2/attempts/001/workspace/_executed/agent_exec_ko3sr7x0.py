import pandas as pd,os
from pathlib import Path
out=Path(os.environ['AGENT_WORKSPACE'])
c=pd.read_csv(out/'county_service_accounts.csv')
r=pd.read_csv(out/'statewide_reconciliation.csv')
print(c.to_string(index=False))
print('\nRECON key rows')
print(r[r.metric.isin(['Unique OPEN facilities in union of county buffers','County-account facility appearances (OPEN)','County-account recorded beds, summed','Unique recorded beds in union of county buffers','Unique recorded beds at Arizona-located facilities','Unique recorded beds at non-Arizona facilities in union','Sum of county bed rates','Arizona-located unique recorded beds / Arizona population','Unique union recorded beds / Arizona population'])].to_string(index=False))