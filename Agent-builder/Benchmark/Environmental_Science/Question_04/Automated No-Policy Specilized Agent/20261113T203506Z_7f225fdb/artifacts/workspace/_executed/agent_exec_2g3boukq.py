import os,json
p=os.path.join(os.environ['AGENT_WORKSPACE'],'skill_task_state.json')
s=json.load(open(p)); s['verified_evidence']=[
 {'finding':'Both rasters have identical EPSG:5070 grid, dimensions 268x254, ~2260.67 m cells, bounds, and NoData footprint (43,766 valid cells).','artifact':'data rasters metadata'},
 {'finding':'Candidate B minus IDW8 is exactly 0 or +2.0 ug/m3 (float tolerance); +2 occurs on 12,947/43,766 valid cells (29.6%), as one contiguous east-side swath spanning almost the full raster height.','artifact':'computed raster difference'},
 {'finding':'69 monitor features; 63 fall on valid raster cells. In-sample raster RMSE IDW8=0.121, candidate B=1.442 ug/m3; this is not independent validation because IDW surface uses training sites.','artifact':'computed monitor sampling'},
 {'finding':'Reconstructed leave-one-out IDW p=2 using 4/8 nearest neighbors gives RMSE 1.072/1.069 and MAE 0.875/0.856 ug/m3. At 33 monitor locations in shifted area, IDW8 LOO RMSE=1.076 vs 2.449 after adding candidate B offset +2.','artifact':'computed LOO cross-validation; spatial dependence may make this optimistic'},
 {'finding':'Method CSV documents IDW-4 and IDW-8 from 69 training sites and states 18 withheld sites, but no withheld-site records/results supplied; candidate B absent from method table.','artifact':'data/epa_2024_interpolation_methods.csv and input inventory'}]
s['completed_operations'] += ['quantified cellwise raster differences and spatial footprint','sampled available monitors; calculated resubstitution metrics and reconstructed IDW4/8 leave-one-out assessment']
s['unresolved']=['candidate B method, provenance, and any regional bias-correction rationale absent','18 withheld monitor identities/observations and independent validation results absent','six monitors outside valid raster footprint; no prediction at those sampled cells']
s['next_action']='Report a conditional screening interpretation; request candidate B provenance and the withheld-site validation dataset before choosing a final surface.'
json.dump(s,open(p,'w'),indent=2); print('updated',p)