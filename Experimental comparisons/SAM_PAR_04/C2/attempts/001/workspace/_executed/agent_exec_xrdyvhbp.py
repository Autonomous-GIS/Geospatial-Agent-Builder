import os,pathlib
s=(pathlib.Path(os.environ['AGENT_WORKSPACE'])/'analysis.py').read_text().splitlines()
for i,line in enumerate(s):
 if 75<i<155: print(f'{i+1}: {line}')