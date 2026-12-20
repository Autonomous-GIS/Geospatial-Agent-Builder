from pathlib import Path
p=Path('/tmp/gis_run_gjo1aokp/workspace/road_development_sensitivity.csv')
print(p.read_text().splitlines()[:3])