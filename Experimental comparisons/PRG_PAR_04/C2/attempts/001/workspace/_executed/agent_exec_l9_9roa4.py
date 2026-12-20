from pathlib import Path
p=Path('/tmp/gis_run_6lqcvrmp/workspace/analysis.py')
s=p.read_text()
for i,l in enumerate(s.splitlines()[130:140],131):print(i,l)
