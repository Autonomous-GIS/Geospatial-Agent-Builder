import os, subprocess
W=os.environ['AGENT_WORKSPACE']; q=subprocess.run(['python',W+'/analysis.py'],capture_output=True,text=True)
print(q.returncode, q.stderr[:500]); note=open(W+'/decision_note.md').read(); print('word_count',len(note.split())); print(note)
