**Joint coverage is nearly county-wide:** 53,678,910 of 53,686,665 county grid cells are valid in both rasters, or **99.9856%**. That represents an estimated **48,311.019 km²** of 30 m cells. The remaining 7,755 cells lack joint coverage.

- [coconino_joint_coverage.json](sandbox:/tmp/gis_run_3rs__z0x/workspace/coconino_joint_coverage.json)
- [joint_coverage.tif](sandbox:/tmp/gis_run_3rs__z0x/workspace/joint_coverage.tif)
- [fitness_for_use.md](sandbox:/tmp/gis_run_3rs__z0x/workspace/fitness_for_use.md)

The GeoTIFF is a 0/1 mask on the land-cover grid (EPSG:5070, 30 m); **1** indicates a cell inside the county with valid data in both inputs. The assessment measures geographic coverage only—it does not establish either raster’s thematic or elevation accuracy, currency, or suitability for a particular analysis.