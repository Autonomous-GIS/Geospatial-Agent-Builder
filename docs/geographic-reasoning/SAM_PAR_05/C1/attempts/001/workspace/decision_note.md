# King County poverty and mapped-road concentration

**Finding.** Across 494 of 495 King County tracts with a positive ACS poverty-universe estimate, tract poverty rate is positively associated with road-centerline length per unit tract area (Pearson *r*=0.338; Spearman ρ=0.339). This is a moderate descriptive association, not evidence that roads cause poverty.

**Changing spatial support.** Replacing focal-tract road density with density in the external ring excluding the focal tract preserves a positive association at all tested distances. Pearson *r* is 0.313, 0.329, and 0.321 for 500 m, 1 km, and 2 km rings; Spearman ρ is 0.337, 0.353, and 0.353. Thus, the association does not reverse or materially change strength: tract boundaries are not the sole spatial support for the pattern, and surrounding urban/built-form context carries a similar poverty ordering. Rank association is slightly stronger at 1–2 km, while linear association is a little weaker than within tracts. Ring measures exclude roads inside the focal tract; rings overlap across tracts.

**Geographic sensitivity.** Small tracts matter. Excluding the smallest 5% of tract areas (25 tracts; cutoff 0.311 km²) reduces within-tract Pearson *r* from 0.338 to 0.276 (Spearman 0.339 to 0.291); all four measures remain positively associated. The full-county pattern therefore partly reflects compact tracts, and tract size/boundaries affect its magnitude. A very large tract (about 1,417 km²) also illustrates how polygon-area density depends on areal support.

Road length is a mapped-network concentration proxy—not accessibility, traffic, road width, or resident-weighted exposure. Lengths and areas were measured in UTM zone 10N; exact coincident line geometries were removed. One tract with a zero poverty-universe denominator was excluded. ACS and road vintages were not supplied. Reported p-values are descriptive only: spatial dependence, overlapping rings, and ACS estimate uncertainty are not modeled.

See `results.csv` for support- and small-tract-sensitivity summaries; `analysis.py` reproduces them. `tract_measures.csv` and `analysis_validation.json` are audit aids.
