import os,pathlib
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
note='''# King County tract poverty-rate maps — decision note

**Measure.** Poverty rate = `below_poverty_est / poverty_universe_est × 100`, joined to 2020-style tract geometries by GEOID (the supplied files do not identify the ACS vintage). Of 495 King County tracts, 494 have a usable rate; tract **53033990100 (Census Tract 9901)** has a zero poverty-universe estimate and is shown hatched gray on both maps—not assigned a zero or dropped. Margins of error/uncertainty metadata were not supplied.

**Classification comparison.** Map A uses five quantiles (roughly equal tract counts: 98–99 per class); its highest class spans **12.9–60.7%**. Map B uses five Fisher–Jenks natural-break classes; its highest class is **>33.7–60.7%**, containing just **9 tracts**. All nine Jenks-high tracts are also in the quantile-high group, but those nine comprise only 9% of Map A’s 99 high-class tracts. Thus Jenks spotlights a small set of extreme rates, while quantiles mark a broader relative-priority tier (including tracts from 12.9% upward). “Highest” is classification-dependent, not a fixed definition of need.

**Recommendation.** Use **Map A (quantiles)** for countywide planning discussion and initial outreach/resource screening: it consistently identifies approximately the highest-rate fifth, rather than allowing the long upper tail to dominate the map. Pair it with the continuous rates and denominators in `map_data.csv`; do not treat the top quintile as a policy eligibility threshold. Map B is useful as a complementary flag for the most extreme observed rates. Before targeting funds, confirm the ACS vintage, obtain margins of error, and consider population counts and other need indicators. The data here support descriptive comparison, not causal conclusions.

**Files.** `map_a.png` = quantiles; `map_b.png` = Fisher–Jenks; `map_data.csv` = tract-level values and both class assignments; `analysis.py` recreates all outputs from the supplied input files.
'''
(ws/'decision_note.md').write_text(note)
print('word count',len(note.split()));print('files',[(x.name,x.stat().st_size) for x in ws.iterdir() if x.name in ['map_a.png','map_b.png','map_data.csv','decision_note.md','analysis.py']])