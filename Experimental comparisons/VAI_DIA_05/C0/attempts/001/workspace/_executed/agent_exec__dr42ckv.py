import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
s=open(p).read()
s=s.replace('import os\nfrom pathlib import Path', 'import os\nimport json\nfrom pathlib import Path\nfrom shapely.geometry import shape, Point')
old='''# Inventory of unique monitor locations and daily records, not county population coverage.
for c in (mi, br):
    g = d[d.county_fips == c]
    name = COUNTIES[c]
    add("coverage", "unique_site_locations", "sites", g.site_num.nunique() if c == mi else np.nan,
        g.site_num.nunique() if c == br else np.nan,
        detail="Unique site_num locations with any 2024 record; these are sparse point monitors.")
    add("coverage", "calendar_days_with_any_record", "days", g.date_local.nunique() if c == mi else np.nan,
        g.date_local.nunique() if c == br else np.nan,
        detail="2024 has 366 calendar days; record availability does not imply county coverage.")

'''
new='''# County polygons are used to verify that site coordinates fall in the reported county.
geo_path = DATA / "counties.geojson"
features = json.loads(geo_path.read_text())["features"]
polygons = {int(f["properties"]["COUNTYFP"]): shape(f["geometry"])
            for f in features if f["properties"]["GEOID"] in ("12011", "12086")}
# Inventory of unique monitor locations and daily records, not county population coverage.
all_sites = d.drop_duplicates(["county_fips", "site_num"])
add("coverage", "unique_site_locations_any_duration", "sites",
    int(all_sites.county_fips.eq(mi).sum()), int(all_sites.county_fips.eq(br).sum()),
    detail="Unique site_num locations with any 2024 record; sparse point monitors.")
add("coverage", "calendar_days_with_any_record", "days",
    int(d.loc[d.county_fips==mi, "date_local"].nunique()),
    int(d.loc[d.county_fips==br, "date_local"].nunique()),
    detail="2024 has 366 days; at least one record on each day does not imply county coverage.")

'''
assert old in s
s=s.replace(old,new)
# add primary site count coverage after site dataframe construction
old2='''county_site = site.groupby("county_fips").site_mean.mean()
mi_avg, br_avg = county_site[mi], county_site[br]
'''
new2='''county_site = site.groupby("county_fips").site_mean.mean()
mi_avg, br_avg = county_site[mi], county_site[br]
add("coverage", "primary_24hr_block_average_site_locations", "sites",
    int((site.county_fips==mi).sum()), int((site.county_fips==br).sum()),
    detail="Distinct sites contributing 24-HR BLK AVG primary series; two vs five is sparse spatial support.")
'''
s=s.replace(old2,new2)
old3='''detail=f"{c_name}; site_num={int(s.site_num)}; {int(s.site_days)} of 366 days; lat={lat:.6f}, lon={lon:.6f} (site days; not area weighted).")'''
new3='''detail=f"{c_name}; site_num={int(s.site_num)}; {int(s.site_days)} of 366 days; lat={lat:.6f}, lon={lon:.6f}; within reported county polygon={polygons[c].covers(Point(lon,lat))} (site days; not area weighted).")'''
assert old3 in s
s=s.replace(old3,new3)
open(p,'w').write(s)
print('updated')