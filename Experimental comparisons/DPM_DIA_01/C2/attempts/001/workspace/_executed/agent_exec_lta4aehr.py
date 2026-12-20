import os,pathlib,geopandas as gpd,pandas as pd,numpy as np,json,pyogrio
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); inp=pathlib.Path(os.environ['AGENT_DATA_DIR'])
files=['king_roads_reviewed.gpkg','road_attribute_audit.csv','review_notes.md','skill_task_state.json']
print('existence', {f:(ws/f).exists() for f in files})
print('sizes',{f:(ws/f).stat().st_size for f in files})
# Read actual output and counts
out=gpd.read_file(ws/'king_roads_reviewed.gpkg',layer='king_roads_reviewed')
aud=pd.read_csv(ws/'road_attribute_audit.csv',low_memory=False)
notes=(ws/'review_notes.md').read_text()
print('layer_meta',pyogrio.read_info(ws/'king_roads_reviewed.gpkg',layer='king_roads_reviewed')['features'],pyogrio.read_info(ws/'king_roads_reviewed.gpkg',layer='king_roads_reviewed')['crs'])
print('out_summary',{'n':len(out),'crs':out.crs.to_string(),'geom_types':out.geom_type.value_counts().to_dict(),'invalid':int((~out.geometry.is_valid).sum()),'empty':int(out.geometry.is_empty.sum()),'zero_len':int((out.geometry.length<=0).sum()),'unique_linearid':out.LINEARID.nunique(),'missing_name':int(out.qa_name_missing.sum()),'missing_rttyp':int(out.qa_rttyp_missing.sum()),'dup_flag':int(out.qa_exact_geom_duplicate.sum()),'boundary_clipped':int(out.boundary_clipped.sum()),'vehicle':int(out.vehicle_candidate.sum()),'lengthkm':out.geometry.length.sum()/1000,'stored_len_equal':bool(np.allclose(out.clip_length_m,out.geometry.length,atol=.001))})
print('audit rows',len(aud),'columns',aud.columns.tolist())
print('audit relevant',aud[(aud.field.isin(['FULLNAME','RTTYP','MTFCC','LINEARID','geometry'])) & (aud.check.isin(['field_summary','uniqueness','exact_duplicate_candidate','no positive-length overlap','boundary extension','positive-length clip output','clipped length']))][['scope','field','check','value','count','denominator','percent','status']].to_string(index=False))
print('notes phrases', {x:(x in notes) for x in ['66,653','66,138','515','334','23,609','23,177','24,109.574','EPSG:32610']})