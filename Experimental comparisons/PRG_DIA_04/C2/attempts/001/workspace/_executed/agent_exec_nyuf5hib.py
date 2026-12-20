import pandas as pd, pathlib, os
h=pd.read_csv(pathlib.Path(os.environ['AGENT_DATA_DIR'])/'hospitals.csv'); ids=[20116828,19316823,22916803]; print(h[h.hospital_id.isin(ids)].to_string(index=False));
import geopandas as gpd
