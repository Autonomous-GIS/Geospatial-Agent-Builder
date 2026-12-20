Delivered and verified:

- [developed_area.py](sandbox:/tmp/gis_run_6gaj9k3t/workspace/developed_area.py)
- [maricopa_developed.gpkg](sandbox:/tmp/gis_run_6gaj9k3t/workspace/maricopa_developed.gpkg)
- [validation.csv](sandbox:/tmp/gis_run_6gaj9k3t/workspace/validation.csv)

The GeoPackage contains **1,009 Maricopa County tracts** and adds developed and valid pixel counts, areas in m², and `developed_share` (0–1). Share is calculated from valid raster cells within each tract, using pixel-center inclusion; it is not based on Census land area. The output’s valid-cell total is 26,550,250 pixels, of which 3,776,777 were classified as developed.

**Classification assumption:** the calculation treats values 21–24 as developed classes. Those values are consistent with NLCD-style coding, but the supplied inputs did not include a legend, so confirm the codes against the raster’s product documentation. The source raster’s nodata value is excluded.

The function processes bounded windows and limits the GDAL cache to 64 MiB. Analytic and chunk-boundary synthetic tests passed, and the output GeoPackage was reopened and checked. Peak process memory was not measured.
