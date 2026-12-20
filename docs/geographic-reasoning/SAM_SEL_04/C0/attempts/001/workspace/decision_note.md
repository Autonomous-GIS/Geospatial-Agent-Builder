# Centre County tract poverty clusters

## Decision and method

The tract-level poverty rate is `below_poverty_est / poverty_universe_est`. The threshold is the **unweighted median across tracts with a defined rate** (8.6606%; 40 of 41 tracts). The one tract with a zero poverty universe has an undefined rate and is omitted rather than treated as zero. A tract qualifies when its rate is greater than or equal to the median. This yields 20 qualifying tracts. Connected components are computed only among qualifying tracts.

`shared_edge` adjacency requires a positive-length common polygon boundary (measured after projection to EPSG:26918; numerical tolerance 1e-6 m). `corner_inclusive` adjacency accepts any common boundary contact, including a point. Components and their member 11-digit GEOIDs are listed in `results.csv`. Group poverty rates there are pooled estimates (sum below poverty / sum poverty universe), distinct from the mean tract rate.

## Comparison

- Shared-edge: 5 groups; component sizes (largest first): 16, 1, 1, 1, 1.
- Corner-inclusive: 5 groups; component sizes (largest first): 16, 1, 1, 1, 1.
- Qualifying tract pairs connected by a corner but not a shared edge: 0.

Corner-inclusive adjacency can only merge shared-edge components, not split them. Results depend on the supplied tract geometries and ACS estimates; no uncertainty intervals or spatial weighting are applied to the median.
