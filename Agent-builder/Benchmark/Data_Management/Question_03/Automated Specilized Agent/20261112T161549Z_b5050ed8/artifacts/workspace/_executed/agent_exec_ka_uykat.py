import os,json,hashlib,sqlite3
from pathlib import Path
import pandas as pd,geopandas as gpd
W=Path(os.environ['AGENT_WORKSPACE']);D=Path(os.environ['AGENT_DATA_DIR'])
required=['brooklyn_facilities.gpkg','brooklyn_facilities_analysis.csv','brooklyn_facilities_review.csv','README_brooklyn_facilities.md','field_dictionary.csv','metadata.json','source_manifest.json','quality_report.json','processing_run.json','build_brooklyn_facilities.py']
print('files_exist', {x:(W/x).exists() for x in required})
for x in ['metadata.json','source_manifest.json','quality_report.json','processing_run.json']:
 json.loads((W/x).read_text())
print('script_hash_matches',hashlib.sha256((W/'build_brooklyn_facilities.py').read_bytes()).hexdigest()==json.loads((W/'processing_run.json').read_text())['script_sha256'])
manifest=json.loads((W/'source_manifest.json').read_text())
print('input_hash_matches',[(x['file'],hashlib.sha256((D/x['file']).read_bytes()).hexdigest()==x['sha256']) for x in manifest['source_files']])
q=json.loads((W/'quality_report.json').read_text())
print('qc key values',q['facility_input_rows'],q['facility_output_rows_gpkg'],q['facility_output_rows_csv'],q['review_csv_rows'],q['geometry']['source_wkt_point_count'],q['geometry']['null_geometry_count'],q['nta_overlay']['matched_point_count'],q['nta_overlay']['unmatched_point_count'],q['nta_overlay']['source_vs_overlay_mismatch_count'])
print('readback gates',{k:v for k,v in q['readback'].items() if isinstance(v,bool)})
con=sqlite3.connect(W/'brooklyn_facilities.gpkg')
print('layer rows',[con.execute(f'SELECT count(*) from "{t}"').fetchone()[0] for t in ['facilities_bk','nta2020_bk_source']])
print('gpkg CRS ids',con.execute('SELECT table_name,srs_id FROM gpkg_contents ORDER BY table_name').fetchall())
print('workspace filesizes',[(x,(W/x).stat().st_size) for x in required])