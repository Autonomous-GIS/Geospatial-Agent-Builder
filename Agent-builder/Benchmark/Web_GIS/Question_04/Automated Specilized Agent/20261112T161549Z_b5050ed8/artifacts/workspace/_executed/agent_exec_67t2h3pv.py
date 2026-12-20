import os,json,re,subprocess,collections,csv
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']);D=Path(os.environ['AGENT_DATA_DIR'])
# Read-back GeoJSON and report
out=json.load(open(W/'reconciled_school_records.geojson')); rep=json.load(open(W/'reconciliation_report.json'))
assert len(out['features'])==120
assert sum(f['properties']['in_feature_service_snapshot'] and f['properties']['in_map_export_snapshot'] for f in out['features'])==106
assert sum(f['properties']['in_feature_service_snapshot'] and not f['properties']['in_map_export_snapshot'] for f in out['features'])==14
assert sum(not f['properties']['in_feature_service_snapshot'] and f['properties']['in_map_export_snapshot'] for f in out['features'])==0
assert all(f['geometry']['type']=='Point' and len(f['geometry']['coordinates'])==2 for f in out['features'])
assert all(abs(f['properties']['Longitude']-f['geometry']['coordinates'][0])<1e-8 and abs(f['properties']['Latitude']-f['geometry']['coordinates'][1])<1e-8 for f in out['features'])
assert rep['shared_record_comparison']['all_shared_equal'] and not rep['shared_record_comparison']['differences']
assert rep['identifier_checks']['ATS_unique_in_service'] and rep['identifier_checks']['ATS_unique_in_map_export']
# Check crosswalk, embedded content and external requests
with open(W/'school_snapshot_crosswalk.csv',encoding='utf8') as f: rows=list(csv.DictReader(f))
assert len(rows)==120
page=(W/'brooklyn_school_explorer.html').read_text()
assert 'const DATA = ' in page and 'renderMap();' in page
assert not re.search(r'(?:src|href)=[\"\']https?://',page,re.I)
assert 'Map-export snapshot only' in page and 'Geographic code' in page
scripts=re.findall(r'<script>(.*?)</script>',page,re.S)
print('scripts',len(scripts),'node',subprocess.run(['node','--check'],input=scripts[0],text=True,capture_output=True).returncode if scripts and subprocess.run(['which','node'],capture_output=True).returncode==0 else 'not available')
if scripts and subprocess.run(['which','node'],capture_output=True).returncode==0:
 p=subprocess.run(['node','--check'],input=scripts[0],text=True,capture_output=True);print(p.stderr[:1000]);assert p.returncode==0
print('readback PASS; records',len(out['features']),'crosswalk',len(rows),'external web refs',bool(re.search(r'(?:src|href)=[\"\']https?://',page,re.I)))
