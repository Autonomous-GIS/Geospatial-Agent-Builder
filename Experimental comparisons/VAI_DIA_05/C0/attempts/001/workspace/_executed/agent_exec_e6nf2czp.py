import os
note='''# Decision note: 2024 PM2.5 comparison

## Conclusion
The supplied observations support a **descriptive difference at the monitored locations**, not a countywide air-quality ranking. In the primary 24-HR BLK AVG series, Miami-Dade’s equal-monitor-weighted mean was **7.79 µg/m³**, versus **6.95 µg/m³** in Broward: Miami-Dade higher by **0.83 µg/m³**. The pooled site-day estimate was similar (+0.82 µg/m³), so the result is not an artifact of simply giving the busier county more weight.

## Coverage and stability
Primary-series coverage is only **2 Miami-Dade sites versus 5 Broward sites**. Each county has at least one record on all 366 days of leap-year 2024, but individual sites have 313–365 days; complete county-date coverage therefore masks gaps at individual monitors. Any-duration records add one Miami-Dade site with sparse 24-hour-only data (three locations total vs five). Site coordinates were checked against `counties.geojson`; all lie inside their reported county, but point-in-polygon agreement does not establish representative spatial coverage. Monitor locations are sparse and unequal, with no supplied area/population weighting or exposure surface.

The direction is fairly stable in the observed network: Miami-Dade’s daily composite was higher on **about 78%** of shared dates, and its monthly site-day mean was higher in **11 of 12 months** (April reversed). Removing either Miami-Dade primary site leaves its mean higher, but the contrast ranges from only **0.29** to **1.38 µg/m³**; thus magnitude depends materially on which of just two Miami-Dade monitors is included. Alternative duration subsets also point the same way, but have different/sparser site-day coverage and are not interchangeable.

## Decision
Report **“2024 monitored-site means were modestly higher in Miami-Dade”**. Do not describe this as a countywide ambient concentration difference, a population exposure contrast, or a causal result. The comparison is one year, with sparse and uneven monitors; daily observations are not independent replicates. `results.csv` preserves monitor, month, leave-one-site-out, and duration sensitivities. `analysis.py` reproduces the summaries from the read-only inputs.
'''
open(os.path.join(os.environ['AGENT_WORKSPACE'],'decision_note.md'),'w').write(note)
print('words',len(note.split()))