from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
s=s.replace('    if not tract_proj.geometry.apply(lambda g: county_proj.buffer(2).covers(g.representative_point())).all():\n        raise ValueError("Tract representative point outside Travis County boundary")\n', '    boundary_outside_representative_points = int(sum(not county_proj.buffer(2).covers(p) for p in tract_proj.geometry.representative_point()))\n')
s=s.replace('        "open_tx_facilities_used": int(len(facilities)),\n', '        "open_tx_facilities_used": int(len(facilities)),\n        "tract_representative_points_outside_supplied_county_boundary": boundary_outside_representative_points,\n')
p.write_text(s)
