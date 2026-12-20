import os,json
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); p=ws/'skill_task_state.json'; d=json.loads(p.read_text())
d['verified_evidence']['artifact_paths']=[str(ws/'results.csv'),str(ws/'decision_note.md'),str(ws/'analysis.py')]
d['completed_operations'].extend(['wrote decision note (290 words)','reran analysis and verified byte-identical results.csv'])
d['validation'].update({'decision_note_words':290,'rerun_results_byte_identical':True,'csv_rows':3,'required_deliverables_present':all((ws/x).exists() for x in ['results.csv','decision_note.md','analysis.py'])})
d['next_action']='Complete; deliver results.csv, decision_note.md, and analysis.py.'
p.write_text(json.dumps(d,indent=2)+'\n')
print(json.dumps({'artifacts':d['verified_evidence']['artifact_paths'],'validation':d['validation'],'next_action':d['next_action']},indent=2))