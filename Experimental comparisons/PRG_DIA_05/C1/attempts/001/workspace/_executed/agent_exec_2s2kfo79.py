import os,pathlib
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
print((w/'results.csv').read_text().splitlines()[:3])