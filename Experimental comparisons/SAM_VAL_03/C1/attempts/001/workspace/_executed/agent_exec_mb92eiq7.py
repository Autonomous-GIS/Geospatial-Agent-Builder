import os
ws=os.environ['AGENT_WORKSPACE']
note='''# Decision note: Centre County poverty-rate clustering

**Decision:** Yes. The supplied tract-level estimated poverty rates show statistically significant positive global spatial autocorrelation under Queen contiguity weights.

Among 41 Centre County census tracts, 40 had a usable rate, calculated as `below_poverty_est / poverty_universe_est`. One tract (GEOID 42027011202) had a zero poverty-universe denominator and was excluded before constructing weights. Queen neighbors share an edge or vertex; weights were row-standardized. The graph for the 40 included tracts had one connected component and no islands.

Global Moran’s I was **0.3548**, versus its randomization-null expectation of **−0.0256**. A one-sided randomization test of positive association used 9,999 permutations of rates over the fixed tract graph (seed 20250308). Sixteen permuted statistics were at least as large as observed; the plus-one Monte Carlo p-value was **0.0017**. This is evidence against spatial randomness in favor of positive clustering for this variable and weights specification.

This is a global result: it does not identify which tracts form clusters. The test treats supplied estimated rates as fixed values and does not account for their sampling error. In particular, one included tract has a poverty-universe estimate of only 20, so its 100% rate may be unstable. The unweighted tract-level analysis also gives each tract equal importance despite differing denominators. Consider ACS uncertainty-aware/stabilized estimates and alternative defensible weights as sensitivity checks before using the finding for policy. The result depends on tract boundaries, rates, weights, and the permutation null; spatial association is not evidence of causation.

Reproduce with `python analysis.py` in the supplied environment. The script reads inputs from `AGENT_DATA_DIR` and writes `results.csv` to `AGENT_WORKSPACE`.
'''
open(os.path.join(ws,'decision_note.md'),'w').write(note)
print('wordcount',len(note.split()))
print('files',[(f,os.path.getsize(os.path.join(ws,f))) for f in ['results.csv','decision_note.md','analysis.py']])