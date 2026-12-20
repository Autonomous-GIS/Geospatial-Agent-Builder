import os
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); p=w/'analysis.py'; s=p.read_text()
s=s.replace('        win = from_bounds(*b, transform=src.transform).round_offsets().round_lengths()\n        win = Window(max(0, win.col_off), max(0, win.row_off),\n                     min(src.width, win.col_off + win.width) - max(0, win.col_off),\n                     min(src.height, win.row_off + win.height) - max(0, win.row_off))', '''        raw_win = from_bounds(*b, transform=src.transform)
        # Expand to whole pixel edges so no boundary cells are lost to rounding.
        c0, r0 = int(np.floor(raw_win.col_off)), int(np.floor(raw_win.row_off))
        c1 = int(np.ceil(raw_win.col_off + raw_win.width))
        r1 = int(np.ceil(raw_win.row_off + raw_win.height))
        c0, r0 = max(0, c0), max(0, r0)
        c1, r1 = min(src.width, c1), min(src.height, r1)
        win = Window(c0, r0, c1 - c0, r1 - r0)''')
s=s.replace('    print("tract_pct_range_median", float(tract_pct.min()), float(np.median(tract_pct)), float(tract_pct.max()))\n','')
p.write_text(s)
(w/'decision_note.md').write_text('''# Coconino County developed-land percentage — decision note

**Use 1.00% as the footprint-wide estimate** (direct dissolved tract footprint: **0.999446%**). The valid-cell-area-weighted tract average is the same (**0.999446%**); the unweighted mean of the 39 tract percentages is **28.645677%** and is not representative of county land area. Equal weighting gives every tract one vote, so small, highly developed Flagstaff-area tracts can dominate vast, sparsely developed tracts. Weighting each tract by its valid raster-cell area restores the county-wide ratio.

The calculation uses the 39 Arizona county-FIPS 005 tract polygons, transformed to the raster's equal-area EPSG:5070 grid. Exact fractional cell coverage was used for both tract calculations and the dissolved footprint; the raster is 30 m. Codes 21–24 were treated as developed, and raster nodata (0) was excluded. The weighted and direct results differ by only about **0.000000000002 percentage points** (floating-point roundoff). The dissolved footprint is 48,332.775 km²; valid raster support is 48,332.186 km² (99.9988%). Developed support is approximately 483.054 km².

**Interpretation is conditional:** the provided raster has no legend or date metadata. Codes 21–24 follow the conventional NLCD-style developed classes; the result should not be presented as a dated/official developed-land statistic until product legend and vintage are confirmed. Fractional boundary-cell coverage assumes the cell class applies uniformly within that cell. See `results.csv`; rerun with `python analysis.py` (or pass `--data-dir` and `--out-dir`).
''')
print('written')