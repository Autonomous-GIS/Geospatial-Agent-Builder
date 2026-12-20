import pathlib,os,json
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); p=w/'pm25_assessment.md'; t=p.read_text(); t=t.replace('and for all 20 common labels in `24 HOUR`.','and for 19 of 20 common labels in `24 HOUR` (one label was higher).')
p.write_text(t)
print('fixed', '19 of 20' in p.read_text())