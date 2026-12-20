import os,pathlib,csv,json,subprocess,sys
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
required=['terrain_cover_pipeline.py','travis_terrain_cover.csv','grid_metadata.json','test_terrain_cover_pipeline.py']
print('artifacts',[(n,(w/n).exists(),(w/n).stat().st_size if (w/n).exists() else None) for n in required])
# independently parse and validate deliverables
rows=list(csv.DictReader((w/'travis_terrain_cover.csv').open()))
m=json.loads((w/'grid_metadata.json').read_text())
aggs={r['cover_group']:r for r in rows if r['summary_type']=='aggregate'}
classes=[r for r in rows if r['summary_type']=='class']
print('aggregate cell counts', {k:int(v['n_cells']) for k,v in aggs.items()})
print('sum classes',sum(int(r['n_cells']) for r in classes),'n rows',len(rows),'coverage',m['coverage'])
print('means', {k:float(v['mean_slope_deg']) for k,v in aggs.items()})
print('grid',m['target_grid']['crs'],m['target_grid']['resolution'],'elev assumption',m['method']['elevation_units_used'])
print('limitations',m['limits'])
assert set(required)==set(required)
assert sum(int(r['n_cells']) for r in classes)==m['coverage']['valid_analysis_cells']
assert sum(int(r['n_cells']) for r in aggs.values())==m['coverage']['valid_analysis_cells']
res=subprocess.run([sys.executable,'-m','pytest','-q',str(w/'test_terrain_cover_pipeline.py')],cwd=w,text=True,capture_output=True)
print('pytest',res.returncode,res.stdout.strip(),res.stderr.strip())