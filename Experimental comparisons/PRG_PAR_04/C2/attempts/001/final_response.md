Implemented and ran both resampling methods on the same **100 m EPSG:26918 grid**. Each covered **289,188 of 289,188** county-center cells (**100%**).

| Method | Mean | Population SD | Min | Median | Max |
|---|---:|---:|---:|---:|---:|
| Nearest | 451.941 | 116.474 | 177.158 | 440.480 | 800.823 |
| Bilinear | 451.936 | 116.182 | 177.881 | 440.531 | 799.566 |

Values are in source raster units; the raster does not declare vertical units. On common valid cells, bilinear-minus-nearest RMSE was 2.687 source units. The note gives the grid, coverage definition, conditional method choice, and limitations.

- [results.csv](sandbox:/tmp/gis_run_6lqcvrmp/workspace/results.csv)
- [decision_note.md](sandbox:/tmp/gis_run_6lqcvrmp/workspace/decision_note.md)
- [analysis.py](sandbox:/tmp/gis_run_6lqcvrmp/workspace/analysis.py)

No independent elevation reference was available for accuracy assessment.
