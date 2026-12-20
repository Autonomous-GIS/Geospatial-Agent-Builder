from pathlib import Path; import os
p=Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson'
print(p.read_text()[:1200])