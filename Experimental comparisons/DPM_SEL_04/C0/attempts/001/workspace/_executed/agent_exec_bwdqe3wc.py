import os, pandas as pd, sqlite3
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR'])
df=pd.read_csv(root/'acs_wa.csv')
print(df.shape, df.columns.tolist())
print(df.head(8).to_string(index=False))
con=sqlite3.connect(root/'tracts_wa.gpkg')
print(pd.read_sql("select table_name,data_type,srs_id from gpkg_contents",con).to_string(index=False))
print(pd.read_sql("select * from gpkg_geometry_columns",con).to_string(index=False))
