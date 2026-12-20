from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'; s=p.read_text()
s=s.replace('print("tract ratios", sorted(zip(tract_pct.round(4), v.round(2)))[:5], sorted(zip(tract_pct.round(4), v.round(2)))[-5:])','print("tract_pct_range_median", float(tract_pct.min()), float(np.median(tract_pct)), float(tract_pct.max()))\n    print("footprint_area_km2", footprint_area / 1e6, "valid_support_pct", vv[0] * 900 / footprint_area * 100)')
p.write_text(s)
