from pathlib import Path
s=Path('/tmp/gis_run_6lqcvrmp/workspace/analysis.py').read_text()
for l in s.splitlines()[133:136]: print(repr(l))