from pathlib import Path
import os,json
ws=Path(os.environ['AGENT_WORKSPACE']); p=ws/'skill_task_state.json'; d=json.loads(p.read_text()); d['validation_gates']['decision_note_word_count']=len((ws/'decision_note.md').read_text().split()); p.write_text(json.dumps(d,indent=2)); print('word count',d['validation_gates']['decision_note_word_count'])