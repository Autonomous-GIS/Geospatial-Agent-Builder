import os,pandas as pd,numpy as np
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'results.csv'; d=pd.read_csv(p)
print('rows',len(d),'nan center',d.center_share.isna().sum(),'nan touch',d.all_touched_share.isna().sum(),'invalid share',((d.center_share<0)|(d.center_share>1)).sum(),((d.all_touched_share<0)|(d.all_touched_share>1)).sum())
print('share center median/mean',d.center_share.median(),d.center_share.mean(),'touch med/mean',d.all_touched_share.median(),d.all_touched_share.mean())
diff=d.share_difference_pp_all_touched_minus_center
print('delta median mean abs max',diff.median(),diff.mean(),diff.abs().median(),diff.abs().max(),'nonzero',int((diff.abs()>1e-8).sum()),'positive',int((diff>1e-8).sum()),'negative',int((diff< -1e-8).sum()))
print('count diff median max',d.valid_cell_count_difference.median(),d.valid_cell_count_difference.max(),'center counts min med',d.center_valid_cells.min(),d.center_valid_cells.median())
print('smallest tracts:')
print(d.sort_values('center_valid_cells').head(10)[['GEOID','zone_area_km2','center_valid_cells','all_touched_valid_cells','center_share','all_touched_share','share_difference_pp_all_touched_minus_center']].to_string(index=False))
print('largest abs diffs:')
print(d.assign(absdiff=diff.abs()).sort_values('absdiff',ascending=False).head(8)[['GEOID','zone_area_km2','center_valid_cells','all_touched_valid_cells','center_share','all_touched_share','share_difference_pp_all_touched_minus_center']].to_string(index=False))
print('boundary range',d.valid_cell_count_difference.describe().to_dict())