from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'brooklyn_park_school_explorer.html'
s=p.read_text().replace('.leaflet-popup-content{font:12px/1.5 inherit;min-width:165px}', '.leaflet-popup-content{font-size:12px;line-height:1.5;min-width:165px}')
p.write_text(s)
print('patched invalid popup font shorthand')