#!/bin/bash
set -e
r.water.outlet input=drain output=basin_snap coordinates=390979.09406340466,4433997.426908621 --overwrite
r.out.gdal input=basin_snap output="/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Hydrology/Question_04/Automated Specilized Agent/20261112T161549Z_b5050ed8/artifacts/workspace/dem_basin_snap.tif" format=GTiff createopt="COMPRESS=LZW" --overwrite
