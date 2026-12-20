import os,pathlib,json
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); p=ws/'skill_task_state.json'; s=json.loads(p.read_text())
s['verified_evidence'].append('Coverage QA: projected county bounding box is within raster extent; 5,797,128 center-mask county cells and zero are invalid under the Rasterio band mask. Projected county polygon area is about 5,217.461 km²; extent and mask checks are recorded in the CSV.')
s['completed_operations'].append('Added explicit raster-extent containment and center-mask invalid-cell checks to CSV; re-executed and confirmed PASS with zero invalid center-mask cells.')
s['unresolved_assumptions']=['Source vintage, classification accuracy, and the 21–24 developed-code interpretation are not independently documented by supplied inputs; thematic/current-condition validity remains unverified.']
p.write_text(json.dumps(s,indent=2))
for name in ['compare_developed_area.py','miami_developed_area_checks.csv','test_developed_area.py','skill_task_state.json']:
 q=ws/name; print(name,q.exists(),q.stat().st_size)
