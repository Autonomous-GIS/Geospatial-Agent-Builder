import os,json
from pathlib import Path
s=json.load(open(Path(os.environ['AGENT_WORKSPACE'])/'king_elevation_summary.json'))
print(json.dumps({k:s['statistics'][k] for k in ['extrema_cell_center_locations_lonlat','coarse_west_east_diagnostic_split_longitude','coarse_west_east_diagnostic','area_weighted_mean','median_unweighted_pixel_sample','min','max','all_touched_area_weighted_mean_sensitivity']},indent=2))