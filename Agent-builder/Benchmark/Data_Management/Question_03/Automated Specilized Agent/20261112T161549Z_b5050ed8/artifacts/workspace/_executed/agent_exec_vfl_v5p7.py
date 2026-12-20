import os,sqlite3,json,hashlib
from pathlib import Path
import pandas as pd, geopandas as gpd, numpy as np
from shapely import wkt
W=Path(os.environ['AGENT_WORKSPACE']);D=Path(os.environ['AGENT_DATA_DIR'])
con=sqlite3.connect(W/'brooklyn_facilities.gpkg')
print('gpkg layers',pd.read_sql_query("select table_name,data_type,srs_id from gpkg_contents",con).to_dict('records'))
for tab in ['facilities_bk','nta2020_bk_source']:
 print(tab, pd.read_sql_query(f'pragma table_info("{tab}")',con)[['name','type','notnull','pk']].to_dict('records')[:8])
fac=gpd.read_file(W/'brooklyn_facilities.gpkg',layer='facilities_bk')
nta=gpd.read_file(W/'brooklyn_facilities.gpkg',layer='nta2020_bk_source')
raw=pd.read_csv(D/'facilities_brooklyn.csv',low_memory=False)
flat=pd.read_csv(W/'brooklyn_facilities_analysis.csv',low_memory=False)
review=pd.read_csv(W/'brooklyn_facilities_review.csv',low_memory=False)
print('rows',len(fac),len(flat),len(review),'geometry',fac.geometry.notna().sum(), 'crs',fac.crs,nta.crs)
print('uids unique/null',fac.uid.nunique(),fac.uid.isna().sum(),'all same IDs',set(fac.uid)==set(raw.uid))
print('geom type/valid',fac.geometry.dropna().geom_type.value_counts().to_dict(),fac.geometry.dropna().is_valid.all())
print('source fields available',len(raw.columns)-1, 'package attrs',len(fac.columns)-1,'cols',fac.columns.tolist())
print('status',fac.nta_join_status.value_counts().to_dict())
print('source/derived mismatch',fac.loc[fac.nta2020_spatial.notna()&fac.nta2020.notna()&(fac.nta2020_spatial!=fac.nta2020),['uid','facname','nta2020','nta2020_spatial','ntaname_spatial']].to_dict('records'))
print('manifest outputs',json.loads((W/'source_manifest.json').read_text())['outputs'])
print('qc review rows',json.loads((W/'quality_report.json').read_text())['review_csv_rows'])
print('file sizes',[(x.name,x.stat().st_size) for x in W.iterdir() if x.is_file() and x.suffix in ['.gpkg','.csv','.md','.json','.py'] and x.name not in ['diag.gpkg']])