import os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'; s=p.read_text()
s=s.replace("lc_n=int(lc_valid.sum()); county_n=int(county_mask.sum())\n", "lc_n=int(lc_valid.sum()); county_n=int(county_mask.sum())\nterrain_county_n=int((slope_valid & county_mask).sum())\n")
s=s.replace("'county_cells_center_in_boundary':county_n,'county_landcover_valid_cells':lc_n,\n      'county_landcover_coverage_pct':100*lc_n/county_n,\n", "'county_cells_center_in_boundary':county_n,'county_landcover_valid_cells':lc_n,\n      'county_landcover_coverage_pct':100*lc_n/county_n,\n      'county_cells_with_valid_terrain':terrain_county_n,\n      'county_terrain_coverage_pct':100*terrain_county_n/county_n,\n")
s=s.replace("'slope_valid_county_cells':int((slope_valid & county_mask).sum()),\n", "'slope_valid_county_cells':terrain_county_n,\n")
p.write_text(s)
