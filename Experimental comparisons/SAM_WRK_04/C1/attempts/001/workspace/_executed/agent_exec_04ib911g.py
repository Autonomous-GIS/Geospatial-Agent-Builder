import os,pathlib,pandas as pd
W=pathlib.Path(os.environ['AGENT_WORKSPACE']); print((W/'results.csv').read_text()); note=(W/'decision_note.md').read_text(); print('words',len(note.split())); print(note)
