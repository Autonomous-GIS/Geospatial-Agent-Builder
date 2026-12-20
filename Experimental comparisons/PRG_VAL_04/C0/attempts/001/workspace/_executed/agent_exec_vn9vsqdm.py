import os, pathlib, re
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
note='''# Centre County tract-to-county poverty estimate

## Decision
Use the sum of tract **below-poverty estimates** divided by the sum of tract **poverty-universe estimates**. For Centre County (Pennsylvania FIPS 42/027), the input contains 41 tracts: 22,319 estimated people below poverty out of a 136,787-person poverty universe, for a county rate of **16.3166%**.

## Comparison
The equivalent weighted tract-rate result is **16.3166%** (difference: **0.0000 percentage points**). This follows because weighting each tract’s below-poverty/universe rate by that same universe cancels the tract denominators, leaving the ratio of summed estimates. One tract has a zero poverty universe and zero below-poverty estimate; its tract rate is undefined, so it is omitted from the tract-rate average and contributes nothing to either county sum. For perspective, the unweighted mean of the 40 defined tract rates is **18.5571%**—not an equivalent county estimate, because it gives small and large tracts equal influence.

## Implementation and checks
`analysis.py` defines `aggregate_county`, validates the relevant inputs, filters with Pennsylvania/Centre FIPS, and calculates both summaries. Running it reads `acs_pa.csv`, writes `results.csv`, and runs three unit tests covering the weighted identity/zero denominator, FIPS filtering, and duplicate-tract rejection; all passed. The estimates are reported as supplied; no uncertainty interval or data vintage was available in the provided files, so neither is inferred here.
'''
(w/'decision_note.md').write_text(note)
print('words',len(re.findall(r"\b[\w.%/+-]+\b",note)))
print('files',[(p.name,p.stat().st_size) for p in w.iterdir() if p.name in ['analysis.py','results.csv','decision_note.md']])