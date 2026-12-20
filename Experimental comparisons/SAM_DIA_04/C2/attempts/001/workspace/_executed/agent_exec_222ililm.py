from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py';s=p.read_text()
s=s.replace('    print("footprint_area_km2", footprint_area / 1e6, "valid_support_pct", vv[0] * 900 / footprint_area * 100)\n','')
s=s.replace('    direct = float(100.0 * dd[0] / vv[0])','    direct = float(100.0 * dd[0] / vv[0])\n    print("footprint_area_km2", footprint_area / 1e6, "valid_support_pct", vv[0] * 900 / footprint_area * 100)')
p.write_text(s)
