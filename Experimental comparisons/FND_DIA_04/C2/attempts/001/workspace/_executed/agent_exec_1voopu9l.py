from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])
for fn in ['low_elevation_development.csv','diagnostic_comparison.csv']:
 print('\n',fn); print((p/fn).read_text()[:3000])
print('audit bytes',(p/'audit.md').stat().st_size)
