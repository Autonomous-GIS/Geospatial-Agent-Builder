from pathlib import Path
p=Path('/tmp/gis_run_h8hbmjt5/workspace/analysis.py');s=p.read_text();s=s.replace('row.geometry.to_crs("EPSG:4326").wkt,','Point(float(row["longitude"]), float(row["latitude"])).wkt,')
s=s.replace('r"\\\\.0$"','r"\\.0$"')
p.write_text(s)
print([l.strip() for l in s.splitlines() if 'geometry_wkt_lonlat' in l or 'county_fips"] = ' in l])