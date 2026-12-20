import os,pandas as pd,numpy as np
from pathlib import Path
d=pd.read_csv(Path(os.environ['AGENT_WORKSPACE'])/'results.csv')
d['ad']=d.share_difference_pp_all_touched_minus_center.abs()
q=d.zone_area_km2.quantile(.25)
g=d[d.zone_area_km2<=q]
print('small q threshold',q,'tracts',len(g),'share changed',int((g.ad>1e-8).sum()),'max delta',g.ad.max(),'mean abs pp',g.ad.mean(),'median count increase %',np.median(100*g.valid_cell_count_difference/g.center_valid_cells))
print('large quartile threshold',d.zone_area_km2.quantile(.75),'mean abs',d[d.zone_area_km2>=d.zone_area_km2.quantile(.75)].ad.mean())
print('result columns',d.columns.tolist())
print('share range',d.center_share.min(),d.center_share.max(),d.all_touched_share.min(),d.all_touched_share.max())
print('developed sum denominator checks',((d.center_developed_cells>d.center_valid_cells).sum()),((d.all_touched_developed_cells>d.all_touched_valid_cells).sum()))