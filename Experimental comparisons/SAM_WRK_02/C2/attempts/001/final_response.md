Updated the analysis to calculate slope in conformal UTM 10N before sampling it onto the land-cover grid. Forest classes (41–43) had a **19.30° median slope** versus **3.09°** for other valid cover classes; mean slopes were **19.73°** and **7.53°**, respectively. Forest classes represented **3,388.4 km² (59.2%)** of the analyzed area.

- [king_terrain_cover.csv](sandbox:/tmp/gis_run_g_pykb58/workspace/king_terrain_cover.csv) — group and land-cover-class statistics
- [geographic_summary.md](sandbox:/tmp/gis_run_g_pykb58/workspace/geographic_summary.md) — findings and geographic interpretation
- [methods.md](sandbox:/tmp/gis_run_g_pykb58/workspace/methods.md) — processing, validation, definitions, and limitations
- [king_terrain_diagnostic.png](sandbox:/tmp/gis_run_g_pykb58/workspace/king_terrain_diagnostic.png) — diagnostic map

**Caveat:** the elevation raster does not specify vertical units or datum. Reported slopes assume elevations are in metres, so the values are conditional on that assumption. The 2024 land-cover vintage is task-supplied; the raster does not independently verify it.
