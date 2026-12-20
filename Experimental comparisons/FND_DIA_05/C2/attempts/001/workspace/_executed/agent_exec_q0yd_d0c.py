import os,pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'; t=p.read_text()
t=t.replace('import pandas as pd\n', 'import pandas as pd\nfrom shapely.geometry import Point, shape\n')
old='''wa_names = {int(f["properties"]["COUNTYFP"]): f["properties"]["NAME"]
            for f in geo["features"] if f["properties"].get("STATEFP") == "53"}
result["county_name"] = result.county_fips.map(wa_names)'''
new='''wa_features = [f for f in geo["features"] if f["properties"].get("STATEFP") == "53"]
wa_names = {int(f["properties"]["COUNTYFP"]): f["properties"]["NAME"] for f in wa_features}
wa_shapes = {int(f["properties"]["COUNTYFP"]): shape(f["geometry"]) for f in wa_features}
# Check reported county assignment using supplied point coordinates; this is an
# administrative-location check, not evidence of spatial representativeness.
site_locations = valid[SITE + ["latitude", "longitude"]].drop_duplicates()
for row in site_locations.itertuples(index=False):
    if row.county_fips not in wa_shapes or not wa_shapes[row.county_fips].covers(Point(row.longitude, row.latitude)):
        raise ValueError(f"Site coordinate outside its reported county: {row}")
result["county_name"] = result.county_fips.map(wa_names)'''
if old not in t: raise SystemExit('target not found')
t=t.replace(old,new); p.write_text(t)
