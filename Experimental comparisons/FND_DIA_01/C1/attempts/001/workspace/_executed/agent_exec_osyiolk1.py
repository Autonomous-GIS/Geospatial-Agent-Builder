import geopandas as gpd, os, pandas as pd
q=os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_fl.gpkg')
g=gpd.read_file(q, rows=2)
print(g.columns.tolist()); print(g.dtypes); print(g.drop(columns='geometry').to_string(index=False)); print('crs',g.crs)
df=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'acs_fl.csv'),dtype=str)
print(df.dtypes); print(df.tail(3).to_string(index=False));
print('states',df.state.unique(),'county codes',df[df.state=='12'].county.nunique())
print(df.median_household_income_usd_est.value_counts(dropna=False).head(10))