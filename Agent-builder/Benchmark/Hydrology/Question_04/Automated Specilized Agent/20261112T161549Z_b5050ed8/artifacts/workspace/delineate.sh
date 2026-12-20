#!/bin/bash
set -e
r.in.gdal input="/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Hydrology/Question_04/Automated Specilized Agent/20261112T161549Z_b5050ed8/artifacts/data/H01_lancaster_dem.tif" output=dem --overwrite
 g.region raster=dem
r.watershed -s elevation=dem accumulation=acc drainage=drain --overwrite memory=1200
r.water.outlet input=drain output=basin coordinates=391058.3539833882,4434098.8825428225 --overwrite
r.out.gdal input=basin output="/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Hydrology/Question_04/Automated Specilized Agent/20261112T161549Z_b5050ed8/artifacts/workspace/dem_basin.tif" format=GTiff createopt="COMPRESS=LZW" --overwrite
r.out.gdal input=acc output="/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Hydrology/Question_04/Automated Specilized Agent/20261112T161549Z_b5050ed8/artifacts/workspace/dem_accumulation.tif" format=GTiff createopt="COMPRESS=LZW" --overwrite
