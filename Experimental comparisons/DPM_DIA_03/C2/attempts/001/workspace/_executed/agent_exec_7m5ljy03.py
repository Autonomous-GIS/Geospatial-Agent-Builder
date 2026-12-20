import os,runpy,csv
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']);runpy.run_path(str(ws/'analysis.py'),run_name='__main__')
rows=list(csv.DictReader((ws/'results.csv').open()))
print(len(rows), next(r['evidence'] for r in rows if r['check']=='elevation_metadata'))
print('note_words',len((ws/'decision_note.md').read_text().split()))
