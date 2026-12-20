from pathlib import Path
p=Path('/tmp/gis_run_6lqcvrmp/workspace/analysis.py')
for i,l in enumerate(p.read_text().splitlines()[120:145],121): print(i,l)
