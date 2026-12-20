# Centre County high-poverty tract connectivity

## Decision and method

A tract is selected when its ACS estimated population below poverty divided by its poverty-universe estimate is at or above the **unweighted median of tract rates**. The median is **8.6606%** (40 tracts with a defined rate); the zero-universe tract has no calculable rate and is excluded from the median and selection. This yields **20 selected tracts** out of 41.

Geometries were checked for null/empty/invalid shapes and reprojected from EPSG:4326 to EPSG:26918 (metres) for topology diagnostics. No geometry repair or snapping was applied. Positive-area overlaps were excluded from adjacency and are separately counted. Rook adjacency requires shared boundary length greater than zero; queen adjacency accepts any boundary-boundary contact, including a point. Connected components include isolated selected tracts. Group labels are deterministic, ordered by minimum GEOID. Results.csv contains all Centre County tracts; group fields are blank for unselected tracts.

## Comparison

- **Shared-edge (rook): 5 groups**, sizes: 16, 1, 1, 1, 1.
- **Corner-inclusive (queen): 5 groups**, sizes: 16, 1, 1, 1, 1.
- High-tract adjacency edges: 23 rook; 23 queen. Positive-area candidate overlaps excluded: 0.

Rook groups:
- R01 (n=1): 42027010300
- R02 (n=16): 42027010500, 42027010600, 42027010700, 42027011301, 42027011302, 42027011303, 42027011401, 42027011503, 42027011504, 42027012000, 42027012100, 42027012300, 42027012400, 42027012500, 42027012600, 42027012800
- R03 (n=1): 42027010802
- R04 (n=1): 42027011101
- R05 (n=1): 42027011800

Queen groups:
- Q01 (n=1): 42027010300
- Q02 (n=16): 42027010500, 42027010600, 42027010700, 42027011301, 42027011302, 42027011303, 42027011401, 42027011503, 42027011504, 42027012000, 42027012100, 42027012300, 42027012400, 42027012500, 42027012600, 42027012800
- Q03 (n=1): 42027010802
- Q04 (n=1): 42027011101
- Q05 (n=1): 42027011800

## Interpretation

Queen groups can only combine rook-connected components through point contacts; these are topological connections, not shared-border connections. Rates are ACS estimates and the median is tract-unweighted, so each tract contributes equally regardless of population or estimate uncertainty. Exact coordinate contact is used; near-misses are not treated as neighbors.
