import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py'); s=open(p).read()
start=s.index("# CSV: one descriptive record.")
end=s.index("# Cartographic elevation-only map",start)
block='''# CSV: one descriptive record. Null vertical units are explicitly rendered as unknown.
dem_hash = hashlib.sha256()
with open(DEM, 'rb') as source_file:
    for block in iter(lambda: source_file.read(8 * 1024 * 1024), b''):
        dem_hash.update(block)
versions = f'rasterio {rasterio.__version__}; GDAL {rasterio.__gdal_version__}; geopandas {gpd.__version__}; numpy {np.__version__}; pyproj {pyproj.__version__}; matplotlib {matplotlib.__version__}'
with open(CSV_OUT, 'w', newline='', encoding='utf-8') as f:
    fields = ['county','state','GEOID','source_sha256','software_versions','elevation_value_units','vertical_datum','surface_type',
              'source_acquisition_date','valid_cell_count','inside_cell_count',
              'valid_pct_rasterized_inside','county_area_km2_geodesic',
              'valid_area_km2_approx','valid_area_to_county_area_ratio_pct_approx',
              'mean','stddev_population','minimum','p01','p05','p25','median','p75','p95','p99','maximum',
              'source_crs','source_pixel_width_degrees','source_pixel_height_degrees',
              'source_dtype','source_nodata','source_scale','source_offset','statistics_sampling']
    row = {'county':'Centre','state':'Pennsylvania','GEOID':str(selected.iloc[0]['GEOID']),
           'source_sha256':dem_hash.hexdigest(),'software_versions':versions,
           'elevation_value_units':'undocumented source units','vertical_datum':'undocumented',
           'surface_type':'undocumented (bare-earth/DSM not established)',
           'source_acquisition_date':'undocumented',
           'valid_cell_count':stats['valid_cell_count'],'inside_cell_count':stats['inside_count'],
           'valid_pct_rasterized_inside':stats['valid_pct_rasterized_inside'],
           'county_area_km2_geodesic':stats['county_area_km2_geodesic'],
           'valid_area_km2_approx':stats['valid_area_km2_approx'],
           'valid_area_to_county_area_ratio_pct_approx':stats['valid_area_to_county_area_ratio_pct_approx'],
           'mean':stats['mean'],'stddev_population':stats['stddev_population'],
           'minimum':stats['minimum'],'p01':stats['p01'],'p05':stats['p05'],
           'p25':stats['p25'],'median':stats['median'],'p75':stats['p75'],
           'p95':stats['p95'],'p99':stats['p99'],'maximum':stats['maximum'],
           'source_crs':stats['source_crs'],
           'source_pixel_width_degrees':stats['source_pixel_width_degrees'],
           'source_pixel_height_degrees':stats['source_pixel_height_degrees'],
           'source_dtype':stats['source_dtype'],'source_nodata':stats['source_nodata'],
           'source_scale':stats['source_scale'],'source_offset':stats['source_offset'],
           'statistics_sampling':stats['inside_mask_method']}
    writer=csv.DictWriter(f,fieldnames=fields); writer.writeheader(); writer.writerow(row)

'''
s=s[:start]+block+s[end:]
open(p,'w').write(s)
print('fixed')