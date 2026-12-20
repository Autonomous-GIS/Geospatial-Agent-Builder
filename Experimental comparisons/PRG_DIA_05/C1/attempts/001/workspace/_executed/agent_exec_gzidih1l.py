import os,pathlib,json
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
print((w/'decision_note.md').read_text())
