**Finding:** Estimated tract poverty rates in King County show strong positive geographic clustering beyond the spatial-randomization null. With row-standardized Queen contiguity weights, global Moran’s \(I=0.43075\), versus an expected \(-0.00203\); the permutation pseudo-p is **0.0001**, the smallest value resolvable with 9,999 permutations. The result is robust to Rook contiguity: \(I=0.47243\), pseudo-p \(=0.0001\).

The analysis included 494 tracts. One tract was excluded because its poverty-universe estimate was zero, making its rate undefined. Local results are also summarized, with 21 tracts passing the Benjamini–Hochberg FDR threshold; local patterns are exploratory and do not account for uncertainty in the underlying estimates.

Created and validated in `AGENT_WORKSPACE`:

- `king_spatial_pattern.json` — global and sensitivity test results, local summary, assumptions, and limitations.
- `tract_spatial_context.csv` — tract-level rates, Queen-neighbor context, local statistics, p-values, pattern labels, and inclusion status.
- `methods.md` — data handling, weights, inference, interpretation, and reproducibility details.