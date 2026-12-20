import os,pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'results.csv'; print(p.read_text());