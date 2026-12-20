import os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
s=s.replace("rows.append(dict(record_type=scope, tract_geoid=geoid, site_num=site_num,\n                     metric=metric, value=value, unit=unit, notes=notes))", """site_row = site_summary[site_summary.site_num == site_num] if site_num != '' else None
    lat = float(site_row.latitude.iloc[0]) if site_row is not None and len(site_row) else ''
    lon = float(site_row.longitude.iloc[0]) if site_row is not None and len(site_row) else ''
    rows.append(dict(record_type=scope, tract_geoid=geoid, site_num=site_num,
                     latitude=lat, longitude=lon, metric=metric, value=value,
                     unit=unit, notes=notes))""")
p.write_text(s)
