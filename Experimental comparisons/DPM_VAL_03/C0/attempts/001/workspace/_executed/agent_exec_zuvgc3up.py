import os,pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'decision_note.md'; print(p.read_text())