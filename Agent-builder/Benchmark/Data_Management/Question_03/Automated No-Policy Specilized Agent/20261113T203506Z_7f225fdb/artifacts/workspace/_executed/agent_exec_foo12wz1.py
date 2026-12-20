import os, json, sqlite3
from pathlib import Path
os.environ['PROJ_LIB']='/bigdata/s0/abk6234/conda_envs/gis_skill_builder/share/proj'
import geopandas as gpd, pandas as pd
W=Path(os.environ['AGENT_WORKSPACE']); gp=W/'brooklyn_facilities_analysis.gpkg'
con=sqlite3.connect(gp)
print('layers',pd.read_sql_query('select table_name,data_type,srs_id from gpkg_contents',con).to_dict('records'))
for layer in ['facilities','nta_2020']:
 g=gpd.read_file(gp,layer=layer)
 print(layer,'count',len(g),'crs',g.crs,'geom null',int(g.geometry.isna().sum()),'geom types',g.geom_type.value_counts(dropna=False).to_dict())
 if layer=='facilities':
  print('uid unique',g.uid.nunique(),'rows',len(g),'fields',len(g.columns),'nta status',g.nta_match_status.value_counts().to_dict(),'latlong_clean null',int(g.latitude_clean.isna().sum()),int(g.longitude_clean.isna().sum()))
  print('all source headers?',len(pd.read_csv(Path(os.environ['AGENT_DATA_DIR'])/'facilities_brooklyn.csv',nrows=0).columns), 'including source_wkt + generated',set(pd.read_csv(Path(os.environ['AGENT_DATA_DIR'])/'facilities_brooklyn.csv',nrows=0).columns)-set(g.columns)-{'geometry'})
print('docs',[(x.name,x.exists(),x.stat().st_size if x.exists() else None) for x in ['README_brooklyn_facilities.md','data_dictionary.csv','metadata.json','qa_report.json','skill_task_state.json'] for x in [W/x]])
from pyproj import CRS
cr=CRS.from_epsg(2263); print('crs axis',[(a.name,a.unit_name) for a in cr.axis_info])
print('qa report',json.loads((W/'qa_report.json').read_text())['source_nta_overlay_status'])