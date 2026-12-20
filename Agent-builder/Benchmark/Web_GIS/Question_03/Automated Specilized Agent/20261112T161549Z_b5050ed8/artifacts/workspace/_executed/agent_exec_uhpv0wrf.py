import pathlib,os,re
A=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'brooklyn-webgis'
for fname,patterns in [('README.md',['school district','Geographic field','600 point','420 distinct']),('index.html',['school district','Geographic field','district values']),('serve.py',['"fields":'])]:
 t=(A/fname).read_text();print(fname)
 for pat in patterns: print(pat, t.lower().count(pat.lower()))
