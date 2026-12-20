import os,sys,time
sys.path.insert(0,os.environ['AGENT_WORKSPACE'])
import analysis
start=time.time();df=analysis.estimate_developed_share(os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_wa.gpkg'),os.path.join(os.environ['AGENT_DATA_DIR'],'landcover_wa.tif'))
print('time rows',time.time()-start,len(df));print(df.head().to_string(index=False))
print('nan',df.center_share.isna().sum(),df.all_touched_share.isna().sum())
print('changes',df.all_touched_minus_center_pp.describe(percentiles=[.5,.9,.95,.99]).to_string())
print('extra',df.extra_all_touched_cells.describe(percentiles=[.5,.9,.95,.99]).to_string())
print('shares',df.center_share.describe().to_string());print('touch shares',df.all_touched_share.describe().to_string())
print('max diff rows',df.reindex(df.all_touched_minus_center_pp.abs().sort_values(ascending=False).index).head(10)[['GEOID','NAME','ALAND_M2','center_valid_cells','all_touched_valid_cells','center_share_pct','all_touched_share_pct','all_touched_minus_center_pp','extra_all_touched_cells']].to_string(index=False))