import os, runpy, json
os.environ['AGENT_DATA_DIR']='/tmp/gis_run_vg21aj75/input'; os.environ['AGENT_WORKSPACE']='/tmp/gis_run_vg21aj75/workspace'
runpy.run_path('/tmp/gis_run_vg21aj75/workspace/analysis.py',run_name='__main__')
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); state=json.loads((w/'skill_task_state.json').read_text())
state['completed_operations'] += ['Generated GeoPackage, scenario audit CSV, decision note (word limit verified), and reproducible Python script','Re-ran script with record-ID/order, null-capacity, polygon coverage, and output-count checks passing']
state['next_action']='Deliver four requested files; retained source record rows and disclose grouping/capacity uncertainties.'
state['validation_results']={'output_features':29,'missing_beds_preserved':4,'polygon_coverage':'29/29','note_words':len((w/'decision_note.md').read_text().split()),'scenario_groups':{'exact':29,'within_100m':28,'within_250m':27},'artifacts_created':{x:(w/x).stat().st_size for x in ['facilities.gpkg','audit.csv','decision_note.md','analysis.py']}}
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print(state['validation_results'])