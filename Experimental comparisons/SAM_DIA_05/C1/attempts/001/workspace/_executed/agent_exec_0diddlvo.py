import os
from pathlib import Path
f=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'; s=f.read_text()
s=s.replace("tracts['exact_duplicate_reduction_pct'] = np.where(tracts.road_length_m>0,100*(tracts.road_length_m-uniq_len)/tracts.road_length_m,0)", "tracts['exact_duplicate_reduction_pct'] = np.where(tracts.road_length_m>0,100*(tracts.road_length_m-uniq_len)/tracts.road_length_m,0).clip(min=0)")
s=s.replace("# Comparison fields are sufficient to interpret both extremes and ordinary references.\ncols=", "# Comparison fields are sufficient to interpret both extremes and ordinary references.\ntracts['density_rank'] = tracts.density_km_per_km2.rank(method='min', ascending=False).astype(int)\ncols=")
s=s.replace("cols=['GEOID','NAME','NAMELSAD','area_km2'", "cols=['density_rank','GEOID','NAME','NAMELSAD','area_km2'")
f.write_text(s)
print('patched')
