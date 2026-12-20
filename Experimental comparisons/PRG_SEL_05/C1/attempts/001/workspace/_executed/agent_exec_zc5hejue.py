import os,pathlib
W=pathlib.Path(os.environ['AGENT_WORKSPACE']); s=(W/'analysis.py').read_text();print('\n'.join(s.splitlines()[:48]));print('---NOTE---'); print((W/'decision_note.md').read_text())