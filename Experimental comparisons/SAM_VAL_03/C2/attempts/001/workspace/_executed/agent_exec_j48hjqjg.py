import os,pathlib
s=(pathlib.Path(os.environ['AGENT_WORKSPACE'])/'analysis.py').read_text(); start=s.index('rows = []'); print(s[start:s.index('out = pd.DataFrame(rows)')])