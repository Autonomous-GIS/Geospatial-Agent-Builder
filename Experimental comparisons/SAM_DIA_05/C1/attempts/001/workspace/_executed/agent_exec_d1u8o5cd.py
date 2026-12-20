import os,json,pandas as pd
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
state=json.loads((w/'skill_task_state.json').read_text())
state['definitions']['measure']='Primary: clipped mapped centerline length divided by projected tract polygon area (km/km²). Census ALAND (km²) is included as a denominator sensitivity, not the primary denominator.'
state['verified_evidence']['date_vintage']='Not supplied in source files; no date inferred.'
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2))
# final integrity checks
csv=pd.read_csv(w/'results.csv',dtype={'GEOID':str}); note=(w/'decision_note.md').read_text()
checks={
 'outputs_present':all((w/f).is_file() for f in ['results.csv','decision_note.md','analysis.py']),
 'note_word_count':len(note.split()),'csv_rows':len(csv),'unique_geoids':csv.GEOID.nunique(),
 'rank_monotonic':csv.density_rank.is_monotonic_increasing,
 'density_sorted':csv.density_km_per_km2.is_monotonic_decreasing,
 'top_geoid':csv.GEOID.iloc[0], 'top_raw_density':csv.density_km_per_km2.iloc[0],
 'top_sensitivity':csv.density_unique_half_boundary_km_per_km2.iloc[0],
 'source_vintage_explicitly_unknown':'unstated' in note,
}
print(json.dumps(checks,indent=2))
