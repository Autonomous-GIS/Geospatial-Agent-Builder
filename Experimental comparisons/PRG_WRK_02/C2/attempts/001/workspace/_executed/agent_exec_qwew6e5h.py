import os,pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'terrain_cover_pipeline.py'
s=p.read_text()
s=s.replace('''        if lc.crs.is_geographic:
            raise ValueError("Land-cover target CRS must use linear units; area/slope expect metres")
        # Validate grid units assumption for the default known target lattice.
        xres, yres = lc.res
        if not (math.isclose(abs(xres), 30.0, abs_tol=1e-6) and math.isclose(abs(yres), 30.0, abs_tol=1e-6)):
            raise ValueError(f"Expected a 30 m land-cover grid, found resolution {lc.res}")
''','''        if lc.crs.is_geographic or str(lc.crs.linear_units).lower() not in ("metre", "meter", "metres", "meters"):
            raise ValueError("Land-cover target CRS must use metre units; area/slope expect metres")
        # This implementation's derivative and area calculation require the supplied
        # north-up, square 30 m target lattice (the input dataset uses EPSG:5070).
        xres, yres = lc.res
        if (not math.isclose(abs(xres), 30.0, abs_tol=1e-6)
                or not math.isclose(abs(yres), 30.0, abs_tol=1e-6)
                or not math.isclose(lc.transform.b, 0.0, abs_tol=1e-12)
                or not math.isclose(lc.transform.d, 0.0, abs_tol=1e-12)):
            raise ValueError(f"Expected a north-up square 30 m land-cover grid, found {lc.transform}")
''')
s=s.replace('''            "analysis": "Travis County terrain steepness by land-cover group",
            "county":''','''            "analysis": "Travis County terrain steepness by land-cover group",
            "software": {"python_packages": {"rasterio": rasterio.__version__, "gdal": rasterio.__gdal_version__, "numpy": np.__version__}},
            "county":''')
p.write_text(s)
print('updated',p.stat().st_size)
