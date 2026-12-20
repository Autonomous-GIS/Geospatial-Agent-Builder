**Estimated tract poverty rates in King County show strong positive geographic clustering beyond chance.** Global Moran’s I was **0.431** using Queen contiguity, with a one-sided permutation **p = 0.0001** (9,999 permutations; the smallest resolvable p-value). The result was robust to a Rook-contiguity sensitivity test (**I = 0.472, p = 0.0001**).

The analysis used 494 tracts with defined rates; one tract had a zero poverty-universe estimate and was excluded from testing, but retained in the context CSV with the reason documented. The test concerns the supplied point estimates and does not account for ACS sampling uncertainty.

- [king_spatial_pattern.json](king_spatial_pattern.json) — global and sensitivity-test evidence, plus exploratory local results
- [tract_spatial_context.csv](tract_spatial_context.csv) — tract rates, neighborhood context, and local statistics
- [methods.md](methods.md) — data handling, test design, and limitations