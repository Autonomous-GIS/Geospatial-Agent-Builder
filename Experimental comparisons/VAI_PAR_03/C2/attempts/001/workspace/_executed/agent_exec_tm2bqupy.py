import os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
s=s.replace('    "nearest_open_pa_hospital_name": nearest_h.name.astype(str).to_numpy(),\n    "nearest_distance_km": nearest_m / 1000.0,','    "nearest_hospital_county": nearest_h.county.astype(str).to_numpy(),\n    "nearest_hospital_type": nearest_h.type.astype(str).to_numpy(),\n    "nearest_distance_km": nearest_m / 1000.0,')
p.write_text(s)
