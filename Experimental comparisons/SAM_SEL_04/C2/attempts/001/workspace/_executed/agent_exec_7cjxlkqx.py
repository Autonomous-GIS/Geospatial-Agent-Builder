import os,pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text().replace('float_format="%.8f"', 'float_format="%.12f"')
p.write_text(s)
print('updated float precision')