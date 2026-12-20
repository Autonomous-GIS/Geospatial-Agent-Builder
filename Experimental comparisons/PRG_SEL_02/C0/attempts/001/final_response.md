Completed the three requested files:

- [developed_area.py](sandbox:/tmp/gis_run_sq4biuor/workspace/developed_area.py) — reusable function and command-line interface.
- [maricopa_developed.gpkg](sandbox:/tmp/gis_run_sq4biuor/workspace/maricopa_developed.gpkg) — results for 1,009 Maricopa County tracts.
- [validation.csv](sandbox:/tmp/gis_run_sq4biuor/workspace/validation.csv) — per-tract metrics and validation checks.

The function processes raster tiles rather than loading the full raster, keeping working arrays bounded by the configurable tile size (default 1,024 × 1,024 pixels). It counts pixel centers within each tract; developed classes are 21–24, and the share denominator is all valid raster pixels within the tract. Areas are reported in square metres.

Validation passed for all 1,009 tracts. Across them, the raster covered 26,550,250 valid pixels, of which 3,776,777 were developed; the area-weighted developed share was approximately **14.23%**.