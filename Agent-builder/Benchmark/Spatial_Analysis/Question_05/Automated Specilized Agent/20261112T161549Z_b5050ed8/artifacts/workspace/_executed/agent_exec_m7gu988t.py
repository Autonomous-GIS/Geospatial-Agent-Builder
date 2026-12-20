import json
from pathlib import Path
ws=Path('.')
for fn in ['skill_task_state.json','older_resident_spatial_analysis.json']:
 p=ws/fn; obj=json.loads(p.read_text())
 if fn=='skill_task_state.json':
  obj['verified_evidence'].append('Independent formula check: age65_share_pct equals 100 × age65_count_estimate / total_population_estimate exactly for every non-null neighborhood; valid shares are within 0–100, denominators positive, and borough/NTA IDs unique.')
  obj['validation_gates']['share_formula_and_ranges']='passed; zero formula discrepancies, invalid denominator/range cases, or duplicate borough/NTA identifiers'
 else:
  obj['validation_checks']={'all_151_geometries_valid':True,'crs':'EPSG:4326','valid_share_formula':'Exact equality to 100 * age65_count_estimate / total_population_estimate for all non-null rows','positive_denominators_and_range':'All valid denominators positive; shares 0–100','duplicate_borough_nta_ids':0}
 p.write_text(json.dumps(obj,indent=2))
print('updated validation evidence in analysis artifacts')