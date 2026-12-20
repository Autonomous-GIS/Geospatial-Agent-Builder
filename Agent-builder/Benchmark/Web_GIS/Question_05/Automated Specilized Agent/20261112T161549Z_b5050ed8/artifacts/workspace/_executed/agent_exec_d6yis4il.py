from pathlib import Path
import os,json,zipfile
W=Path(os.environ['AGENT_WORKSPACE']);p=W/'index.html';s=p.read_text();old='<p class="foot">Coordinates are supplied in EPSG:4326 and displayed using Web Mercator. Click/keyboard-select records; drag to pan, wheel or use +/− to zoom. No distances or areas are calculated.</p>'
new='<p class="foot">Coordinates: supplied in EPSG:4326; displayed using Web Mercator. No distances or areas are calculated. Source metadata timestamps: parks 2026-10-16; NTAs 2026-11-02; schools have no date field. These are not a common observation date.</p>'
assert old in s;s=s.replace(old,new);p.write_text(s)
# README temporal note and missing-data caveats
read=W/'README_explorer.md';txt=read.read_text();txt=txt.replace('The GeoJSON conversion retains each source feature, all source attribute names and values, and the exact source geometry coordinates (validated against the source geometries).', 'The park layer carries `:created_at`/`:updated_at` metadata of 2026-10-16 (UTC) on the supplied records and `acquisitiondate` values; the NTA layer carries `:created_at`/`:updated_at` 2026-11-02 (UTC); the school layer has no date field. These are supplied record metadata, not a shared observation period. Park acquisition dates are carried through as source attributes, not interpreted as the observation period. The GeoJSON conversion retains each source feature, all source attribute names and values, and the exact source geometry coordinates (validated against the source geometries).')
txt=txt.replace('Zero matches indicate no associated source record under the stated predicate; they do not imply missing/unknown data.', 'Zero matches indicate no associated source record under the stated predicate; they do not imply missing/unknown data. Park addresses are null for 824 of 2,061 source records and acquisition dates are null for 92; this incompleteness is preserved.')
read.write_text(txt)
# Report refresh
rp=W/'evaluation_report.json';r=json.loads(rp.read_text());r['source_time_metadata']={'parks':{'record_created_updated_utc':'2026-10-16T13:05:07.827Z (same on all records)','acquisitiondate':'source attribute ranges from 1686-04-27 to 2026-06-08 with 92 nulls; not treated as observation period'},'neighborhoods':{'record_created_updated_utc':'2026-11-02T19:20:20.395Z (same on all records)'},'schools':'no date/time field in supplied layer'}
r['integrity_checks']['nulls']={'park_address':824,'park_acquisitiondate':92,'school_attributes':'no nulls observed','neighborhood_attributes':'no nulls observed'}
r['delivery_checks']['mock_runtime']['all_neighborhood_views']={'checked':69,'count_check':'app filters were compared against precomputed park-intersects and school-within membership index for all 69 NTAs','zero_feature_example':{'nta':'Green-Wood Cemetery (BK0771)','parks':0,'schools':0}}
r['status']='Built; data-integrity, neighborhood-index (all 69 NTAs), JavaScript syntax, mocked DOM/canvas execution, and static HTTP checks passed. Real-browser behavior and performance remain unverified.'
rp.write_text(json.dumps(r,indent=2))
include=['index.html','parks.geojson','schools.geojson','neighborhoods.geojson','park_nta_membership.json','school_nta_membership.json','nta_label_points.json','README_explorer.md','evaluation_report.json'];zp=W/'brooklyn_park_school_explorer.zip'
with zipfile.ZipFile(zp,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for fn in include:z.write(W/fn,arcname=fn)
print('patched temporal metadata, report and bundle',zp.stat().st_size)