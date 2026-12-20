import os,pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'; s=p.read_text(); print('\n'.join(s.splitlines()[:100]))