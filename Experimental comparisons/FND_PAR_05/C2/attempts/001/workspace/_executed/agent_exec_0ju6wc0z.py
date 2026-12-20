from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
s=s.replace("        poly_area_km2=county_geom.area/1e6\n        ncounty", "        poly_area_km2=county_geom.area/1e6\n        # Descriptive thirds across the projected county's east-west extent.\n        xmin, _, xmax, _ = county_geom.bounds\n        xcentres = transform.c + (np.arange(cover.shape[1]) + 0.5) * transform.a\n        sector = np.minimum(2, np.maximum(0, ((xcentres - xmin) / (xmax - xmin) * 3).astype(int)))\n        ncounty")
s=s.replace("                 **meta}\n            rows.append(row)", "                 'steep_developed_west_third_pct':100*int((dev_joint & (slope>=threshold) & (sector[None,:]==0)).sum())/nsteep if nsteep else 0,\n                 'steep_developed_middle_third_pct':100*int((dev_joint & (slope>=threshold) & (sector[None,:]==1)).sum())/nsteep if nsteep else 0,\n                 'steep_developed_east_third_pct':100*int((dev_joint & (slope>=threshold) & (sector[None,:]==2)).sum())/nsteep if nsteep else 0,\n                 **meta}\n            rows.append(row)")
p.write_text(s)
print('updated script')