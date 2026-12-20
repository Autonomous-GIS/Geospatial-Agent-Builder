import os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'build_brooklyn_facilities.py'
s=p.read_text()
s=s.replace("dict_rows.append({'layer':'facilities_bk','field':c,'storage_type':typ,'description_or_handling':desc})", "dict_rows.append({'layer':'facilities_bk','field':'geom' if c=='geometry' else c,'storage_type':typ,'description_or_handling':('GeoPackage physical geometry column `geom` (exposed as active geometry `geometry` by GeoPandas); source Point WKT in EPSG:2263, null for 148 records.' if c=='geometry' else desc)})")
s=s.replace("dict_rows.append({'layer':'nta2020_bk_source','field':c,'storage_type':typ,'description_or_handling':desc})", "dict_rows.append({'layer':'nta2020_bk_source','field':'geom' if c=='geometry' else c,'storage_type':typ,'description_or_handling':('GeoPackage physical geometry column `geom`; supplied NTA boundaries retained in EPSG:4326.' if c=='geometry' else desc)})")
p.write_text(s)
print('dictionary geometry references updated')