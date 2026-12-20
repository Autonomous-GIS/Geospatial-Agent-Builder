For Coconino County, the mapped developed-class percentage is **0.99750%** using all valid cells and **0.99866%** using only nonwater valid cells: excluding water raises the estimate by **0.00116 percentage points**. I recommend the nonwater-valid denominator when reporting developed cover as a percentage of nonwater land.

- [denominator_check.csv](denominator_check.csv)
- [decision_note.md](decision_note.md) — 282 words
- [analysis.py](analysis.py)

The calculation excludes 7,306 nodata cells within the county’s center-selected area. **Important limitation:** the raster has no product legend or observation date. The developed and water codes are treated as NLCD-style codes (21–24 and 11, respectively), so confirm that assumption against the source metadata before treating the figures as authoritative.
