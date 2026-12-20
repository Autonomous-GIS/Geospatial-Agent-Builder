from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
s=s.replace('from rasterio.mask import mask\n','from rasterio.mask import mask\nfrom rasterio.features import geometry_mask\n')
s=s.replace('    arr, _ = mask(ds, [county_geom], crop=True, all_touched=False, filled=False)\n', '    arr, out_transform = mask(ds, [county_geom], crop=True, all_touched=False, filled=False)\n')
s=s.replace('    valid_n = int(values.size)\n', '    valid_n = int(values.size)\n    center_selected = geometry_mask([county_geom], band.shape, out_transform,\n                                     invert=True, all_touched=False)\n    selected_n = int(center_selected.sum())\n    nodata_inside_n = int((center_selected & ~valid).sum())\n    if selected_n != valid_n + nodata_inside_n:\n        raise ValueError("Center-selected pixel accounting does not reconcile")\n')
s=s.replace('    raster_crs = ds.crs.to_string()\n', '''    raster_crs = ds.crs.to_string()
    # Boundary-rule sensitivity only; both calculations still exclude nodata.
    touch_arr, _ = mask(ds, [county_geom], crop=True, all_touched=True, filled=False)
    touch_band = touch_arr[0]
    touch_valid = ~np.ma.getmaskarray(touch_band)
    touch_values = touch_band.data[touch_valid]
    touch_valid_n = int(touch_valid.sum())
    touch_dev_n = int(np.isin(touch_values, DEVELOPED_CODES).sum())
    touch_water_n = int(np.isin(touch_values, WATER_CODES).sum())
    touch_all_pct = 100 * touch_dev_n / touch_valid_n
    touch_nonwater_pct = 100 * touch_dev_n / (touch_valid_n - touch_water_n)
''')
s=s.replace('                "developed_percent", "water_cells_excluded_from_denominator",\n                "pixel_area_m2", "developed_area_km2", "denominator_area_km2", "raster_crs"])\n', '                "developed_percent", "water_cells_excluded_from_denominator",\n                "center_selected_cells_in_county", "nodata_cells_inside_county_excluded",\n                "valid_cell_coverage_percent", "pixel_area_m2", "developed_area_km2",\n                "denominator_area_km2", "raster_crs"])\n')
s=s.replace('                    0 if label == "all_valid_including_water" else water_n,\n                    f"{pixel_m2:.3f}", f"{developed_n*pixel_m2/1e6:.6f}",\n', '                    0 if label == "all_valid_including_water" else water_n,\n                    selected_n, nodata_inside_n, f"{100*valid_n/selected_n:.9f}",\n                    f"{pixel_m2:.3f}", f"{developed_n*pixel_m2/1e6:.6f}",\n')
s=s.replace('The raster is EPSG:5070 with 30 m cells (900 m²); areas use that projected grid. No categorical resampling or geometry repair was performed. CSV reports the two denominators and their shared numerator.\n\n**Important source limitation.**', 'The raster is EPSG:5070 with 30 m cells (900 m²); areas use that projected grid. Of {selected_n:,} center-selected cells, {nodata_inside_n:,} are nodata and excluded; mapped-cell coverage is {100*valid_n/selected_n:.5f}%. As a boundary-rule sensitivity check, `all_touched=True` gives {touch_all_pct:.5f}% (all valid) and {touch_nonwater_pct:.5f}% (nonwater). No categorical resampling or geometry repair was performed. CSV reports both denominators, their shared numerator, and nodata coverage.\n\n**Important source limitation.**')
p.write_text(s)
