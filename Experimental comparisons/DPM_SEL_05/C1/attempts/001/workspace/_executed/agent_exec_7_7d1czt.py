import os,pathlib
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); p=w/'analysis.py'; s=p.read_text()
s=s.replace("""    pa['county_for_comparison'] = pa.county_spatial_geoid.where(pa.county_assignment_status == 'source_spatial_match')
    pa.loc[pa.county_assignment_status != 'source_spatial_match', 'comparison_usable'] = False
    pa.loc[pa.county_assignment_status != 'source_spatial_match', 'comparison_record_status'] = 'excluded_geographic_assignment'
""", """    pa['county_for_comparison'] = pa.county_spatial_geoid.where(
        (pa.county_assignment_status == 'source_spatial_match') &
        (pa.coordinate_status == 'stable_within_2024'))
    bad_geo = pa.county_assignment_status != 'source_spatial_match'
    bad_coords = pa.coordinate_status != 'stable_within_2024'
    pa.loc[bad_geo | bad_coords, 'comparison_usable'] = False
    pa.loc[bad_geo, 'comparison_record_status'] = 'excluded_geographic_assignment'
    pa.loc[~bad_geo & bad_coords, 'comparison_record_status'] = 'excluded_coordinate_conflict'
""")
p.write_text(s)
n=w/'decision_note.md'; text=n.read_text().replace('If future records conflict or fall on multiple/no polygons, retain both facts, flag the site, and exclude it from county comparisons pending resolution;', 'If coordinates vary within a site or source assignments conflict or fall on multiple/no polygons, retain both facts, flag the site, and exclude it from county comparisons pending resolution;'); n.write_text(text)
print('word count',len(text.split()))
