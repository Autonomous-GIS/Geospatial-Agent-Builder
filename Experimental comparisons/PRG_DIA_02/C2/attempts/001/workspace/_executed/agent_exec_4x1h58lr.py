import os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'king_elevation.py'
s=p.read_text()
needle='''        touched_weighted_mean = (float(np.average(vals_touched, weights=touched_weight))
                                 if vals_touched.size else None)
        raster_metadata = {'''
repl='''        touched_weighted_mean = (float(np.average(vals_touched, weights=touched_weight))
                                 if vals_touched.size else None)
        # Location and coarse west/east contrast are an internal geographic
        # plausibility diagnostic, not an independent elevation benchmark.
        rr_valid, cc_valid = np.nonzero(valid)
        x_valid = tr.c + (cc_valid + 0.5) * tr.a
        y_valid = tr.f + (rr_valid + 0.5) * tr.e
        i_min, i_max = int(np.argmin(vals)), int(np.argmax(vals))
        extrema_locations = {
            "min": {"value": float(vals[i_min]), "longitude": float(x_valid[i_min]), "latitude": float(y_valid[i_min])},
            "max": {"value": float(vals[i_max]), "longitude": float(x_valid[i_max]), "latitude": float(y_valid[i_max])}}
        west_east_midpoint = (geom.bounds[0] + geom.bounds[2]) / 2
        east_cell = x_valid >= west_east_midpoint
        west_cell = ~east_cell
        row_weights_valid = row_area[rr_valid]
        regional = {}
        for label, mask_region in (("west", west_cell), ("east", east_cell)):
            regional[label] = {"valid_cell_count": int(mask_region.sum()),
                               "area_weighted_mean": float(np.average(vals[mask_region], weights=row_weights_valid[mask_region])) if mask_region.any() else None}
        raster_metadata = {'''
assert needle in s
s=s.replace(needle,repl)
s=s.replace('''            "stddev_population_unweighted_pixel_sample": float(vals.std(ddof=0)),
            "all_touched_valid_cell_count": valid_touched_count,''','''            "stddev_population_unweighted_pixel_sample": float(vals.std(ddof=0)),
            "extrema_cell_center_locations_lonlat": extrema_locations,
            "coarse_west_east_diagnostic_split_longitude": float(west_east_midpoint),
            "coarse_west_east_diagnostic": regional,
            "all_touched_valid_cell_count": valid_touched_count,''')
s=s.replace('''                "Band units are absent; physical elevation units cannot be confirmed.",
                "Boundary cells are selected whole by center; fractional coverage was not calculated."''','''                "Band units are absent; physical elevation units cannot be confirmed.",
                "West/east pattern and extrema locations are internal plausibility checks, not independent source validation.",
                "Boundary cells are selected whole by center; fractional coverage was not calculated."''')
p.write_text(s)
import subprocess,sys
r=subprocess.run([sys.executable,str(p)],capture_output=True,text=True,timeout=300)
print('rc',r.returncode,'out',r.stdout[-1000:],'err',r.stderr[-1500:])