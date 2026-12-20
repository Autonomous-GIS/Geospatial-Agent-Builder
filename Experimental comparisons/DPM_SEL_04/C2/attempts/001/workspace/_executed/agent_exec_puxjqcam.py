from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
s=s.replace('''keep = [KEY, "NAME_geo", "NAMELSAD", "STATEFP", "COUNTYFP", "TRACTCE", "GEOIDFQ",
        "ALAND", "AWATER", "INTPTLAT", "INTPTLON", "geometry", "NAME_acs",''','''joined["geometry_wkt_epsg4326"] = joined.geometry.to_wkt(rounding_precision=7, trim=True)
keep = [KEY, "NAME_geo", "NAMELSAD", "STATEFP", "COUNTYFP", "TRACTCE", "GEOIDFQ",
        "ALAND", "AWATER", "INTPTLAT", "INTPTLON", "geometry_wkt_epsg4326", "NAME_acs",''')
s=s.replace('''joined["geometry"] = joined.geometry.to_wkt(rounding_precision=7, trim=True)
out = joined[keep].rename(columns={"NAME_geo": "geography_name", "NAME_acs": "acs_name",
                                   "geometry": "geometry_wkt_epsg4326",''','''out = joined[keep].rename(columns={"NAME_geo": "geography_name", "NAME_acs": "acs_name",''')
s=s.replace('''if not (N == 495 and out[KEY].nunique() == N):
    # This is a diagnostic, not a hard-coded expectation for future data; current source
    # inputs are checked against the counts in the report below.
    pass
''','')
p.write_text(s)
print('updated script')