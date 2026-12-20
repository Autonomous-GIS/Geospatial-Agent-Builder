import os,pathlib
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); note='''# Field-review recommendation: Centre County, Pennsylvania

**Recommend Group G01** for the first field review. It is the largest contiguous cluster of qualifying tracts by summed estimated total population: **32,686 people across 8 tracts**. Its members are Census Tracts **113.01, 115.03, 115.04, 120, 121, 124, 125, and 126**. Their estimated poverty rates range from 26.45% to 100.00%.

## Method and results

Poverty rate is `below_poverty_est / poverty_universe_est`. Among the 40 Centre County tracts with a calculable rate, the 75th percentile using linear interpolation is **17.1551%**. Tracts at or above that cutoff qualify (10 tracts). A tract with a zero poverty-universe estimate was excluded from percentile calculation because its rate is undefined.

I defined contiguity as neighboring polygons sharing more than 1 cm of boundary in projected EPSG:5070; point-only contacts do not connect groups. The 10 qualifying tracts form three components:

| Group | Qualifying tracts | Summed estimated total population |
|---|---:|---:|
| G01 (recommended) | 8 | 32,686 |
| G02 | 1 | 3,979 |
| G03 | 1 | 2,982 |

The CSV lists each qualifying tract, its rate and estimates, component membership and population, and the recommendation flag. `analysis.py` reproduces the calculation from the read-only inputs.

## Interpretation

Treat these as screening estimates for prioritizing review, not confirmed current headcounts or individual-level poverty measures. Validate local conditions and access before deployment. The recommended group ranks highest on summed **total population estimate**, not necessarily on poverty-universe population or count of people below poverty.
'''; (ws/'decision_note.md').write_text(note); print('word count',len(note.split())); print([p.name for p in ws.iterdir() if p.name in ['results.csv','analysis.py','decision_note.md']])