import os,pathlib,json,pandas as pd
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); statep=ws/'skill_task_state.json'; d=json.loads(statep.read_text())
d['validation_gates']=["Input geometry/null/empty/invalid audit: passed; none found in direct subset","Deterministic ownership edge/corner/crossing-line tests: passed","Tiled vs direct reference tile grouped count/length comparison: passed; 47 groups, zero mismatches, 1e-6 m length tolerance","Full direct vs tiled source FID and grouped count/length comparison: passed; FID sets equal, zero mismatched groups","CSV read-back: 47 rows, 10 expected columns, no missing values; script compiles and completed successfully"]
d['next_action']="Complete; deliver the three requested artifacts and summarize validation and ownership interpretation."
statep.write_text(json.dumps(d,indent=2))
csv=pd.read_csv(ws/'tiling_comparison.csv')
print('sizes',[(n,(ws/n).stat().st_size) for n in ['tiled_roads.py','tiling_comparison.csv','diagnostics.md']])
print('diagnostics says missing label?', 'MISSING' in (ws/'diagnostics.md').read_text())
print('rows/ref tiles',len(csv),csv.tile_id.nunique(), 'all equality', (csv.count_difference==0).all(),(csv.length_difference_m.abs()<=1e-6).all())
print('run summary',json.loads((ws/'run_summary.json').read_text()))