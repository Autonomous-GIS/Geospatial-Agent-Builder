The two calculations agree closely:

| Method | Developed-land area |
|---|---:|
| Center of each 30 m cell inside Miami-Dade | **114,978.7800 ha** |
| Fractional polygon intersections for boundary cells | **114,978.7472 ha** |

The absolute difference is **0.0328 ha** (about **328 m²**), or **0.0000285%** of the fractional estimate. The raster extent contains the county geometry, and none of the 5,797,128 center-mask county cells are invalid under the raster mask. All **4 tests passed**.

The estimate treats raster codes **21–24** as developed classes. The supplied inputs do not include a legend or source-vintage information, so that class interpretation and the result’s thematic accuracy are **not independently verified**; this is an estimate from the supplied raster, not a claim about current ground conditions.

**Deliverables**
- [compare_developed_area.py](sandbox:/tmp/gis_run_z1tvzrq0/workspace/compare_developed_area.py)
- [miami_developed_area_checks.csv](sandbox:/tmp/gis_run_z1tvzrq0/workspace/miami_developed_area_checks.csv)
- [test_developed_area.py](sandbox:/tmp/gis_run_z1tvzrq0/workspace/test_developed_area.py)

Run the tests with `python -m pytest -q test_developed_area.py`.
