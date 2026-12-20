import os,sys
sys.path.insert(0,os.environ['AGENT_WORKSPACE']);import analysis
D=os.environ['AGENT_DATA_DIR'];x=analysis.estimate_developed_share(D+'/tracts_wa.gpkg',D+'/landcover_wa.tif')
a=x.ALAND_M2.quantile(.25);b=x.ALAND_M2.quantile(.75)
for nm,y in [('small',x[x.ALAND_M2<=a]),('large',x[x.ALAND_M2>=b]),('all',x)]:
 print(nm,'median extra % center', (100*y.extra_all_touched_cells/y.center_valid_cells).median(), 'p90', (100*y.extra_all_touched_cells/y.center_valid_cells).quantile(.9), 'share shift abs>0',sum(y.all_touched_minus_center_pp.abs()>1e-9),'gt1pp',sum(y.all_touched_minus_center_pp.abs()>1))
print('share shift positive negative', (x.all_touched_minus_center_pp>0).sum(),(x.all_touched_minus_center_pp<0).sum(),(x.all_touched_minus_center_pp==0).sum())