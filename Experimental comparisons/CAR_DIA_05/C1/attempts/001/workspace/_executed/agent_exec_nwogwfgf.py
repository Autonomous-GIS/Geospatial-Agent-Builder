import os,subprocess
p=subprocess.run(['python',os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')],capture_output=True,text=True)
print(p.returncode,p.stdout,p.stderr[:1000])
import pandas as pd
x=pd.read_csv(os.path.join(os.environ['AGENT_WORKSPACE'],'map_data.csv'));print(x.shape,x.columns.tolist(),x.isna().sum().sum());print(x[['exact_duplicate_excess_km','mapped_road_km']].sum().to_dict())