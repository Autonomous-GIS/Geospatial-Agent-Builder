import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'hospitals.csv')
df=pd.read_csv(p)
print(df.shape); print(df.dtypes.to_string()); print(df.head(10).to_string())
import fiona
p2=os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_fl.gpkg')
print(fiona.listlayers(p2))