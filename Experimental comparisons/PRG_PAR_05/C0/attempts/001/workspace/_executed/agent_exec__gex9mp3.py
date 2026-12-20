import os,sys,numpy as np,pandas as pd
sys.path.insert(0,os.environ['AGENT_WORKSPACE']);import analysis
D=os.environ['AGENT_DATA_DIR'];df=analysis.estimate_developed_share(D+'/tracts_wa.gpkg',D+'/landcover_wa.tif')
print('rows',len(df),'extras zero?',(df.extra_all_touched_cells==0).sum())
d=df.all_touched_minus_center_pp
print('diff median abs, p90abs, range, means',d.abs().median(),d.abs().quantile(.9),d.min(),d.max(),d.mean())
print('alltouch more cell count avg/median',df.extra_all_touched_cells.mean(),df.extra_all_touched_cells.median())
# lowest area quartile and high area quartile comparison
q1=df.ALAND_M2.quantile(.25);q3=df.ALAND_M2.quantile(.75)
for name,x in [('smallest quartile',df[df.ALAND_M2<=q1]),('largest quartile',df[df.ALAND_M2>=q3]),('all',df)]:
 print(name,len(x),'landarea cutoff', (q1 if name=='smallest quartile' else q3 if name=='largest quartile' else ''),'median cell count',x.center_valid_cells.median(),'median abs diff',x.all_touched_minus_center_pp.abs().median(),'p90 abs',x.all_touched_minus_center_pp.abs().quantile(.9),'max',x.all_touched_minus_center_pp.abs().max())
print('most discrepancies')
print(df.loc[df.all_touched_minus_center_pp.abs().nlargest(5).index,['GEOID','ALAND_M2','center_valid_cells','all_touched_valid_cells','center_share_pct','all_touched_share_pct','all_touched_minus_center_pp']].to_string(index=False))
print('invalid output ranges',df[['center_share','all_touched_share']].min().to_dict(),df[['center_share','all_touched_share']].max().to_dict())
# data classes counts developed classification provenance notes
