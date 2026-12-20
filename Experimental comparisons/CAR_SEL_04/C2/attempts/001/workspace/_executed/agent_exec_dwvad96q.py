import os,pathlib,json,subprocess,struct,csv
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); p=w/'analysis.py'
s=p.read_text().replace('roads = roads[roads.geometry.notna() & ~roads.geometry.is_empty].copy()','roads = roads[roads.geometry.apply(lambda geom: geom is not None and not geom.is_empty)].copy()')
p.write_text(s)
note='''# Decision note — Centre County reference map

**Map job.** Locate recorded OPEN hospital points in Centre County and show their relationship to county roads. No target audience, print scale, positional-accuracy standard, or data vintage was specified; this is a static, county-scale reference map, not a navigation or access/coverage map.

**Sources and selection.** Used only the supplied `counties.geojson`, `roads_pa.gpkg` (`roads` layer), and `hospitals.csv`. Centre County was selected by GEOID `42027`. Hospitals were filtered to state `PA`, county FIPS `42027`, and status `OPEN`, yielding **3 records**. The source has generic facility names (“Pennsylvania”), so map labels identify the records by their supplied facility type (rehabilitation, psychiatric, general acute care), not by institution name.

**Road categories and counts.** “Major” is defined for this map as TIGER MTFCC `S1100` primary plus `S1200` secondary roads: **336 source line-feature records**. “Local” is MTFCC `S1400`: **6,709 records**. Counts are records in the supplied layer filtered to `county_geoid=42027`, not unique named routes or mileage. Those line geometries are clipped to the county boundary for display. Other MTFCC classes (including ramps, trails, walkways, and service roads) are omitted, so the displayed set is intentionally not a complete inventory of every transportation feature.

**Projection and limits.** All layers were transformed from EPSG:4326 to UTM zone 18N (EPSG:26918), a local projected CRS suitable for this county view; the 10 km graphic scale is in projected metres. The boundary and input coordinates were technically checked for geometry validity and hospital points were confirmed inside the county polygon. Input vintages and positional accuracy are not supplied, and no independent authoritative/geographic ground-truth comparison was possible. “OPEN” reflects the supplied file only; it does not establish present-day operating status. Treat the map as an orientation reference, not a legal boundary or operational service map.
'''
(w/'decision_note.md').write_text(note)
# Run final script
r=subprocess.run(['python',str(p)],capture_output=True,text=True,timeout=180)
print('run',r.returncode,r.stdout.strip(),'stderr',r.stderr[-1000:])
from PIL import Image
im=Image.open(w/'map.png'); im.verify(); im=Image.open(w/'map.png')
with open(w/'map_data.csv',newline='') as f: data=list(csv.DictReader(f))
print('image',im.format,im.size,'bytes',(w/'map.png').stat().st_size)
print('csv',data)
print('files',[(name,(w/name).stat().st_size) for name in ['map.png','map_data.csv','decision_note.md','analysis.py']])
print('words',len(note.split()))
