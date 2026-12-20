import os,pathlib,json,geopandas as gpd,zipfile
W=pathlib.Path(os.environ['AGENT_WORKSPACE']); D=pathlib.Path(os.environ['AGENT_DATA_DIR'])
p=W/'index.html';s=p.read_text().replace('[[-74.0419,40.5695],[-73.8335,40.7392]]','[[-74.0425,40.5689],[-73.8330,40.7395]]');p.write_text(s)
# Recompute truthful bbox coverage directly from extent coordinates used in app
n=gpd.read_file(D/'nta_brooklyn.gpkg'); sch=gpd.read_file(D/'schools_brooklyn.gpkg'); x0,y0,x1,y1=-74.0425,40.5689,-73.8330,40.7395
assert x0<=min(n.total_bounds[0],sch.total_bounds[0]) and y0<=min(n.total_bounds[1],sch.total_bounds[1]) and x1>=max(n.total_bounds[2],sch.total_bounds[2]) and y1>=max(n.total_bounds[3],sch.total_bounds[3])
q=json.loads((W/'qa_report.json').read_text()); q['checks']['brooklyn_button_bbox_covers_neighborhood_extent']=True;q['checks']['brooklyn_button_extent_wgs84']=[x0,y0,x1,y1]
(W/'qa_report.json').write_text(json.dumps(q,indent=2,ensure_ascii=False))
with zipfile.ZipFile(W/'nyc_explorer_bundle.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for f in ['index.html','parks.geojson','schools.geojson','neighborhoods.geojson','README.md','qa_report.json']:z.write(W/f,arcname=f)
print('coverage test passed',n.total_bounds.tolist(),sch.total_bounds.tolist());print('updated bundle')