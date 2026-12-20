import os,pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'brooklyn-webgis/serve.py'
print(p.read_text())