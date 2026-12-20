import os, pandas as pd, sqlite3
D=os.environ['AGENT_DATA_DIR']
p=os.path.join(D,'hydrology_storm_scenario.csv')
print(pd.read_csv(p).to_string(index=False))
g=os.path.join(D,'H02_regional.gpkg')
c=sqlite3.connect(g)
print('\nLayers:')
print(pd.read_sql_query('select table_name,data_type,srs_id from gpkg_contents',c).to_string(index=False))