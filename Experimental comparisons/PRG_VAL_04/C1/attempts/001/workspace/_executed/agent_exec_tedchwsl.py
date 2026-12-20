import os, pathlib
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
note='''# Decision note: Centre County poverty rate

**Result.** The tract estimates aggregate to **22,319 people below poverty** out of a **poverty universe of 136,787**, yielding a crude county poverty rate of **16.316609% (16.32%)**. The CSV retains the numerator, denominator, tract count, rate scale, and the two comparison methods.

**Method and comparison.** `analysis.py` filters Pennsylvania (state FIPS 42), Centre County (county FIPS 027), validates tract keys and estimates, sums the below-poverty counts and poverty-universe denominators separately, then divides the totals. It independently computes tract-level percentages and takes their poverty-universe-weighted mean. Both yield 16.316609%; the difference is zero to the CSV's displayed precision. This equivalence follows because weighting each tract rate by its denominator reproduces the ratio of summed counts to summed denominators. An unweighted average of tract rates would not be an appropriate county rate.

There are 41 tract records, of which 40 have positive denominators. One tract has a zero denominator and zero numerator; its tract rate is undefined, and its zero weight means it does not affect the weighted summary. The input tract GEOIDs match the 41 Centre County tract GEOIDs in the supplied polygon file.

**Interpretation/limits.** This is a county rate constructed from the supplied tract point estimates, not an independently sourced county estimate. Input files do not specify the ACS period/vintage or provide margins of error, so the period cannot be stated and sampling uncertainty cannot be assessed here. Treat this as a descriptive estimate; no missing or suppressed values were imputed, and no spatial allocation was needed. `analysis.py` includes arithmetic and invalid-input checks and writes `results.csv` to `AGENT_WORKSPACE`.
'''
(w/'decision_note.md').write_text(note)
print('words',len(note.split()))
print('files',[(p.name,p.stat().st_size) for p in w.iterdir() if p.is_file()])
