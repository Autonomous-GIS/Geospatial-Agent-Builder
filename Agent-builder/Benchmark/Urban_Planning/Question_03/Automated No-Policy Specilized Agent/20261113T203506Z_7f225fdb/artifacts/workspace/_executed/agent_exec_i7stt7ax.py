import os, pandas as pd, geopandas as gpd, json
W=os.environ['AGENT_WORKSPACE']; D=os.environ['AGENT_DATA_DIR']
print('workspace',W)
for f in ['bronx_allocation_neighborhood_comparison.csv','bronx_allocation_neighborhood_comparison.gpkg','bronx_allocation_comparison_summary.json','skill_task_state.json']:
 p=os.path.join(W,f); print(f, os.path.exists(p), os.path.getsize(p) if os.path.exists(p) else None)
csv=pd.read_csv(os.path.join(W,'bronx_allocation_neighborhood_comparison.csv'))
print('csv rows cols',csv.shape,'unique',csv.nta2020.nunique(),'totals',csv.units_population_proportional.sum(),csv.units_equal_per_NTA.sum())
print('csv duplicates',csv.nta2020.duplicated().sum(),'missing pop',csv.estimated_residents.isna().sum(),'age NA',csv.older_adult_share_pct.isna().sum())
print('CSV row anomalies',csv.loc[csv.nta2020.eq('QN0151'),['nta2020','ntaname','estimated_residents','units_population_proportional','units_equal_per_NTA']].to_dict('records'))
geo=gpd.read_file(os.path.join(W,'bronx_allocation_neighborhood_comparison.gpkg'))
print('gpkg rows crs geom',len(geo),geo.crs,geo.geometry.is_valid.all(),geo.nta2020.nunique())
summary=json.load(open(os.path.join(W,'bronx_allocation_comparison_summary.json')))
print('summary',summary)
