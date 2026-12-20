import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'developed_area.py')
s=open(p).read()
s=s.replace('    out = Path(output_path)\n    out.parent.mkdir(parents=True, exist_ok=True)\n', '    out = Path(output_path)\n    if out.resolve() in {Path(raster_path).resolve(), Path(tracts_path).resolve()}:\n        raise ValueError("output_path must not overwrite an input")\n    out.parent.mkdir(parents=True, exist_ok=True)\n')
s=s.replace('    with rasterio.open(raster_path) as src:', '    # Keep GDAL block caching well below the 2 GiB working-memory ceiling.\n    with rasterio.Env(GDAL_CACHEMAX=64 * 1024 * 1024), rasterio.open(raster_path) as src:')
open(p,'w').write(s)
print('cache set', 'GDAL_CACHEMAX=64 * 1024 * 1024' in s)