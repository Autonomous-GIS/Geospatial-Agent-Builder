import os,pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'pm25_assessment.md'
t=p.read_text()
t=t.replace('The matched site/POC panel showed a lower annual mean for 56 of 57 common labels in each of the first two strata, and for 19 of 20 common labels in `24 HOUR` (one label was higher).', 'The matched site/POC panel showed a lower annual mean for 56 of 57 common labels in `1 HOUR`, 55 of 57 in `24-HR BLK AVG`, and 18 of 20 in `24 HOUR`; the remaining labels in each stratum had higher means.')
p.write_text(t)
print('corrected statement:',[line for line in t.splitlines() if 'matched site/POC panel showed' in line][0])