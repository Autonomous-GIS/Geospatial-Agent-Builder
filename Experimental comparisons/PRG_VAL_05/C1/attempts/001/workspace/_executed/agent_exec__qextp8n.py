from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
s=s.replace('''    regional_m = _regional_length_m(r, w)
    county_m = float(parts.length_m.sum())
''','''    regional_m = _regional_length_m(r, w)
    full_input_m = float(np.asarray(shapely.length(r.geometry.array), dtype=float).sum())
    county_m = float(parts.length_m.sum())
''')
s=s.replace('''        "county_allocated_total_km": county_m / 1000,
        "independent_dissolved_region_total_km": regional_m / 1000,
''','''        "county_allocated_total_km": county_m / 1000,
        "independent_dissolved_region_total_km": regional_m / 1000,
        "full_input_linework_total_km": full_input_m / 1000,
        "line_length_outside_county_union_km": (full_input_m - regional_m) / 1000,
''')
p.write_text(s)
