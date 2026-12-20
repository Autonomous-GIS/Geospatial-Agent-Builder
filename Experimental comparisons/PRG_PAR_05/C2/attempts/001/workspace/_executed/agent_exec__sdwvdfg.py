import os,pandas as pd
from pathlib import Path
d=pd.read_csv(Path(os.environ['AGENT_WORKSPACE'])/'results.csv')
d['ad']=d.share_difference_pp_all_touched_minus_center.abs()
d['count_increase_pct']=100*d.valid_cell_count_difference/d.center_valid_cells
for label,g in [('smallest quartile',d[d.zone_area_km2<=d.zone_area_km2.quantile(.25)]),('largest quartile',d[d.zone_area_km2>=d.zone_area_km2.quantile(.75)]),('all',d)]:
 print(label,len(g),'area threshold',g.zone_area_km2.max() if label=='smallest quartile' else g.zone_area_km2.min() if label=='largest quartile' else '-', 'mean abs pp',g.ad.mean(),'max abs pp',g.ad.max(),'median valid count increase %',g.count_increase_pct.median(),'share changed',sum(g.ad>1e-8))
print('small tracts with material abs delta >=1pp')
print(d[(d.zone_area_km2<=d.zone_area_km2.quantile(.25))&(d.ad>=1)][['GEOID','zone_area_km2','center_valid_cells','valid_cell_count_difference','center_share','all_touched_share','share_difference_pp_all_touched_minus_center']].sort_values('ad',ascending=False).to_string(index=False))