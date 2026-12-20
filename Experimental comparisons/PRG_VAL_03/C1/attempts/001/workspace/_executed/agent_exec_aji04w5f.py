import os,sys
sys.path.insert(0,os.environ['AGENT_WORKSPACE']); import analysis
county,hosp=analysis.load_inputs(os.environ['AGENT_DATA_DIR'])
c=county.to_crs(analysis.ANALYSIS_CRS).geometry.union_all(); h=hosp.to_crs(analysis.ANALYSIS_CRS)
h=h[h.status.str.strip().str.upper().eq('OPEN')].copy(); h['dist_km']=h.geometry.distance(c)/1000
outside=h[h.county.str.upper()!='PIMA'].sort_values('dist_km')
print(outside[['hospital_id','name','state','county','dist_km']].head(15).to_string(index=False))