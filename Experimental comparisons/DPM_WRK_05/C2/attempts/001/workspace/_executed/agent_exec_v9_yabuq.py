from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
s=s.replace('records = []\nraw_sindex', 'records = []\nunique_county_hits = {}\nraw_sindex')
s=s.replace('positive_uniq = uniq_len > 0.001\n    records.append', 'positive_uniq = uniq_len > 0.001\n    for source_idx in uniq_idx[positive_uniq]:\n        unique_county_hits[int(source_idx)] = unique_county_hits.get(int(source_idx), 0) + 1\n    records.append')
s=s.replace('"measurement_crs": AREA_CRS,\n}', '"unique_line_geometries_with_positive_length_in_multiple_counties": int(sum(n > 1 for n in unique_county_hits.values())),\n    "measurement_crs": AREA_CRS,\n}')
p.write_text(s)
print('updated')