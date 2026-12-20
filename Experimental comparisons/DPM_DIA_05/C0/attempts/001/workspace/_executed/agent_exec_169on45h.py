import pandas as pd,os
A=pd.read_csv(os.environ['AGENT_WORKSPACE']+'/audit.csv')
print(A[['metric','value','unit']].to_string(index=False))