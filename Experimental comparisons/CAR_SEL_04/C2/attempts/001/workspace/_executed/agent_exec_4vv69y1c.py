import os,pathlib
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); p=w/'analysis.py'; s=p.read_text()
s=s.replace('''# Source feature counts, computed from selected input records (not clipped pieces).
raw_selected_counts = roads_all.loc[roads_all.MTFCC.isin(major_codes + [local_code]), "MTFCC"].value_counts()
counts = {
    "Major roads": int(sum(raw_selected_counts.get(code, 0) for code in major_codes)),
    "Local roads": int(raw_selected_counts.get(local_code, 0)),
}
assert len(roads_all) == 8123  # explicit audit checkpoint for supplied input
assert counts["Major roads"] == 336 and counts["Local roads"] == 6709
assert len(hospitals) == 3
''','''# Counts represent selected source records whose clipped geometry remains
# nonempty and is actually drawn. Retain pre-clip counts for transparent audit.
source_counts = roads_all.loc[roads_all.MTFCC.isin(major_codes + [local_code]), "MTFCC"].value_counts()
source_records = {
    "Major roads": int(sum(source_counts.get(code, 0) for code in major_codes)),
    "Local roads": int(source_counts.get(local_code, 0)),
}
counts = {
    "Major roads": int(roads.loc[roads.map_category == "Major roads"].shape[0]),
    "Local roads": int(roads.loc[roads.map_category == "Local roads"].shape[0]),
}
omitted_outside = {k: source_records[k] - counts[k] for k in counts}
assert len(roads_all) == 8123  # explicit audit checkpoint for supplied input
assert source_records == {"Major roads": 336, "Local roads": 6709}
assert counts == {"Major roads": 315, "Local roads": 6545}
assert omitted_outside == {"Major roads": 21, "Local roads": 164}
assert len(hospitals) == 3
''')
s=s.replace('''{"feature_category": "Major roads", "mapped_feature_count": counts["Major roads"],
     "source_mtfcc": "S1100; S1200", "count_basis": "source road feature records, county_geoid=42027",
     "map_treatment": "S1100 primary + S1200 secondary; clipped to county for display"},
    {"feature_category": "Local roads", "mapped_feature_count": counts["Local roads"],
     "source_mtfcc": "S1400", "count_basis": "source road feature records, county_geoid=42027",
     "map_treatment": "S1400 local neighborhood/rural/city streets; clipped to county for display"},
    {"feature_category": "OPEN hospitals", "mapped_feature_count": len(hospitals),
     "source_mtfcc": "", "count_basis": "CSV rows: PA, county_fips=42027, status=OPEN",
     "map_treatment": "Point locations; type labels (source names are generic)"},
''','''{"feature_category": "Major roads", "mapped_feature_count": counts["Major roads"],
     "source_records_selected": source_records["Major roads"],
     "selected_records_with_no_county_intersection": omitted_outside["Major roads"],
     "source_mtfcc": "S1100; S1200", "count_basis": "nonempty clipped source line-feature records",
     "map_treatment": "S1100 primary + S1200 secondary; clipped to county for display"},
    {"feature_category": "Local roads", "mapped_feature_count": counts["Local roads"],
     "source_records_selected": source_records["Local roads"],
     "selected_records_with_no_county_intersection": omitted_outside["Local roads"],
     "source_mtfcc": "S1400", "count_basis": "nonempty clipped source line-feature records",
     "map_treatment": "S1400 local neighborhood/rural/city streets; clipped to county for display"},
    {"feature_category": "OPEN hospitals", "mapped_feature_count": len(hospitals),
     "source_records_selected": len(hospitals), "selected_records_with_no_county_intersection": 0,
     "source_mtfcc": "", "count_basis": "CSV rows: PA, county_fips=42027, status=OPEN",
     "map_treatment": "Point locations; type labels (source names are generic)"},
''')
s=s.replace('''Road counts are source line-feature records; not unique routes or mileage. Other road classes omitted.''','''Counts are nonempty county-clipped source line records; not routes or mileage. Outside and other classes omitted.''')
p.write_text(s)
note='''# Decision note — Centre County reference map

**Map job.** Locate recorded OPEN hospital points in Centre County and show their relationship to county roads. No target audience, print scale, positional-accuracy standard, or data vintage was specified; this is a static, county-scale reference map, not a navigation or access/coverage map.

**Sources and selection.** Used only the supplied `counties.geojson`, `roads_pa.gpkg` (`roads` layer), and `hospitals.csv`. Centre County was selected by GEOID `42027`. Hospitals were filtered to state `PA`, county FIPS `42027`, and status `OPEN`, yielding **3 records**. The source has generic facility names (“Pennsylvania”), so map labels identify records by supplied facility type (rehabilitation, psychiatric, general acute care), not institution name.

**Road categories and mapped counts.** “Major” is defined as TIGER MTFCC `S1100` primary plus `S1200` secondary roads; “local” is `S1400`. Lines were selected from the supplied roads layer by `county_geoid=42027`, intersected with the county polygon, and clipped for display. The map and CSV count only records with nonempty clipped geometry: **315 major** and **6,545 local road features**. The county-id filter initially selected 336 major and 6,709 local records; 21 and 164, respectively, had no geometry inside the county and are excluded from mapped counts. Counts are line-feature records, not unique named routes or mileage. Other MTFCC classes (including ramps, trails, walkways, and service roads) are omitted, so this is not a complete transportation inventory.

**Projection and limits.** All layers were transformed from EPSG:4326 to UTM zone 18N (EPSG:26918), a local projected CRS suitable for this county view; the 10 km graphic scale uses projected metres. Input geometries were checked for validity, and hospital points were confirmed inside the county polygon. Input vintages and positional accuracy are not supplied, and no independent authoritative ground-truth comparison was possible. “OPEN” reflects the supplied file only; it does not establish present-day operating status. Treat this as an orientation reference, not a legal boundary or operational service map.
'''
(w/'decision_note.md').write_text(note)
print('updated')