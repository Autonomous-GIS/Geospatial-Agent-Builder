import pathlib,os
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'align_study_rasters.py'
s=p.read_text()
s=s.replace('''        if int(np.ma.count(le)) != int(lc_valid.sum()):
            raise AssertionError("Land-cover output validity differs from expected county/source mask")
        if np.any(~inside & ~np.ma.getmaskarray(le)) or np.any(~inside & ~np.ma.getmaskarray(ev)):
''','''        if int(np.ma.count(le)) != int(lc_valid.sum()):
            raise AssertionError("Land-cover output validity differs from expected county/source mask")
        if not np.array_equal(~np.ma.getmaskarray(le), lc_valid):
            raise AssertionError("Land-cover output mask differs from expected county/source mask")
        if not np.array_equal(le.data[lc_valid], lc_data[lc_valid]):
            raise AssertionError("Land-cover source values changed during direct crop")
        if not np.array_equal(~np.ma.getmaskarray(ev), elev_valid):
            raise AssertionError("Elevation output mask differs from expected warp/county mask")
        if np.any(~inside & ~np.ma.getmaskarray(le)) or np.any(~inside & ~np.ma.getmaskarray(ev)):
''')
s=s.replace('''            "validation": {"reopened_files": True, "both_crs_transform_dimensions_equal": True,
                           "valid_pixels_within_county": True,
''','''            "validation": {"reopened_files": True, "both_crs_transform_dimensions_equal": True,
                           "landcover_source_pixel_values_exact": True,
                           "landcover_mask_matches_expected": True,
                           "elevation_mask_matches_expected_warp_and_county": True,
                           "valid_pixels_within_county": True,
''')
p.write_text(s)
print('patched',p)
