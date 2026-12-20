import pathlib,os
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'audit.csv'; print(p.read_text()[-1000:])