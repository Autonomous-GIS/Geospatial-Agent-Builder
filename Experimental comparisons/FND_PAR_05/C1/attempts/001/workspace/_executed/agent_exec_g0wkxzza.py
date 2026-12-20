import os,csv,json, pathlib, math
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
for n in ['results.csv','analysis.py','decision_note.md','diagnostics.json','skill_task_state.json']:
 p=w/n; print(n,p.exists(),p.stat().st_size if p.exists() else None)
rows=list(csv.DictReader(open(w/'results.csv'))); d=json.load(open(w/'diagnostics.json'))
print('rows',len(rows),'shares',[(x['slope_threshold_deg'],int(x['developed_cells_at_or_above_threshold']),int(x['developed_cells_terrain_usable']),float(x['share_usable_developed_pct'])) for x in rows])
print('sum consistency',[(int(x['developed_cells_at_or_above_threshold'])/int(x['developed_cells_terrain_usable'])*100-float(x['share_usable_developed_pct'])) for x in rows])
print('validations',d['county_landcover_valid_cells']==d['county_cells'],d['slope_valid_county_cells']==d['county_cells'],d['developed_landcover_valid_cells']==d['developed_terrain_usable_cells'],int(rows[0]['developed_cells_at_or_above_threshold'])>=int(rows[1]['developed_cells_at_or_above_threshold']))
print('note words',len((w/'decision_note.md').read_text().split()))
print('script validity excerpt')
s=(w/'analysis.py').read_text()
for term in ['center=valid[1:-1,1:-1].copy()','DEVELOPED={21,22,23,24}','Resampling.bilinear','slope>=t']: print(term,term in s)
