import os,pathlib,subprocess,sys,json,csv,math
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); data=pathlib.Path(os.environ['AGENT_DATA_DIR'])
t=subprocess.run([sys.executable,'-m','pytest','-q',str(ws/'test_terrain_cover_pipeline.py')],cwd=ws,text=True,capture_output=True)
r=subprocess.run([sys.executable,str(ws/'terrain_cover_pipeline.py'),'--elevation',str(data/'elevation_tx.tif'),'--landcover',str(data/'landcover_tx.tif'),'--counties',str(data/'counties.geojson'),'--csv',str(ws/'travis_terrain_cover.csv'),'--metadata',str(ws/'grid_metadata.json')],cwd=ws,text=True,capture_output=True)
print('tests',t.returncode,t.stdout.strip(),t.stderr)
print('pipeline',r.returncode,r.stderr,r.stdout.strip())
rows=list(csv.DictReader(open(ws/'travis_terrain_cover.csv'))); meta=json.load(open(ws/'grid_metadata.json'))
assert len(rows)==17
agg={x['cover_group']:x for x in rows if x['summary_type']=='aggregate'}
assert int(agg['developed']['n_cells'])+int(agg['other']['n_cells'])==meta['coverage']['valid_analysis_cells']
assert abs(float(agg['developed']['mean_slope_deg'])-2.8326)<1e-6
assert meta['target_grid']['crs']=='EPSG:5070' and meta['target_grid']['resolution']==[30.0,30.0]
assert sum(int(x['n_cells']) for x in rows if x['summary_type']=='class')==meta['coverage']['valid_analysis_cells']
assert all(math.isfinite(float(x['mean_slope_deg'])) for x in rows)
print('independent checks passed: rows',len(rows),'aggregate means',agg['developed']['mean_slope_deg'],agg['other']['mean_slope_deg'],'areas ha',agg['developed']['area_ha'],agg['other']['area_ha'])
for p in ['terrain_cover_pipeline.py','travis_terrain_cover.csv','grid_metadata.json','test_terrain_cover_pipeline.py','skill_task_state.json']:
 print(p,(ws/p).stat().st_size)
