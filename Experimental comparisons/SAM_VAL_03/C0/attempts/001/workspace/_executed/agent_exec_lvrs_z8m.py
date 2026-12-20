import os
ws=os.environ['AGENT_WORKSPACE']
note='''# Decision note: poverty-rate spatial clustering

**Conclusion:** Yes. Estimated poverty rates are positively and statistically significantly clustered across Centre County census tracts under a global Moran’s I test.

The analysis defines each tract’s rate as `below_poverty_est / poverty_universe_est` and uses row-standardized queen contiguity (tracts touching at an edge or corner). Of 41 county tracts, 40 had a defined rate; tract 112.02 has a zero poverty-universe estimate and was excluded. The 40-tr act neighbor graph is connected with no isolated tracts.

Global Moran’s I is **0.3548**, above its randomization expectation of **−0.0256** (n=40). A one-sided randomization test for positive autocorrelation, using **99,999 permutations**, gives **z=4.07, p=0.00117** (plus-one empirical tail probability). This is evidence against spatial randomness and supports positive clustering.

As a sensitivity check, excluding the two additional tracts with poverty-universe estimates below 100 (20 and 55) leaves 38 tracts and yields **I=0.4768, p=0.00010** with the same contiguity/permutation approach; the conclusion is not driven by those small-denominator tracts.

`results.csv` contains each tract’s estimates, rate, queen-neighbor count and mean neighboring rate, plus the global test result. `analysis.py` reproduces the main test and CSV from the read-only inputs using `AGENT_DATA_DIR` and writes to `AGENT_WORKSPACE`.

**Cautions:** Rates are treated as observed values with equal weight per tract; ACS estimate uncertainty is not modeled, and the supplied inputs do not identify a data year. Moran’s I establishes global spatial association, not causation or the location of specific local clusters.
'''
# fix accidental typo formatting
note=note.replace('40-tr act','40-tract')
open(ws+'/decision_note.md','w').write(note)
print(len(note.split()),note)