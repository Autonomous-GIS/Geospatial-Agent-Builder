import os, runpy
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
s=s.replace("hosp = hosp.loc[(hosp.status == 'OPEN') & hosp.latitude.between(-90,90) & hosp.longitude.between(-180,180)\n    & hosp.latitude.notna() & hosp.longitude.notna()].copy()\nhg =", "hosp = hosp.loc[(hosp.status == 'OPEN') & hosp.latitude.between(-90,90) & hosp.longitude.between(-180,180)\n    & hosp.latitude.notna() & hosp.longitude.notna()].copy()\n# Limit projection/distance calculations to a local geographic envelope first. A 0.25-degree\n# margin greatly exceeds 5 km here and contains the verified 7-km nearest outside facility;\n# this avoids applying UTM zone 18 to unrelated nationwide coordinates.\nminx,miny,maxx,maxy = tracts.loc[(tracts.STATEFP.astype(str).str.zfill(2) == '42') & (tracts.COUNTYFP == COUNTY_FIPS)].total_bounds\nmargin_deg = 0.25\nhosp = hosp.loc[hosp.longitude.between(minx-margin_deg,maxx+margin_deg) &\n                hosp.latitude.between(miny-margin_deg,maxy+margin_deg)].copy()\nhg =")
s=s.replace("class_labels.append(f'{left}{bounds[i]:.1f}, {bounds[i+1]:.1f}]%')", "class_labels.append(f'{left}{bounds[i]:.3f}, {bounds[i+1]:.3f}]%')")
p.write_text(s)
runpy.run_path(str(p),run_name='__main__')