import os,pathlib,json,subprocess,sys
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
p=w/'decision_note.md';s=p.read_text()
old='**Independent diagnosis.** Independently checked 40 geographically spread tracts against exhaustive WGS84 inverses from GeographicLib (all 1,604 destinations per tract): no winner disagreements; selected-distance maximum difference was 3.6e-13 km. A full spherical Haversine ranking diagnostic Ranking by unscaled Euclidean longitude/latitude degrees changes 110/1,765 assignments: degrees are angular, and a longitude degree is physically shorter than a latitude degree in Arizona. A spherical Haversine check changes one assignment, tract 04013104205:'
new='**Independent diagnosis.** Checked 40 geographically spread tracts against exhaustive WGS84 inverses from the independent GeographicLib implementation (all 1,604 destinations per tract): no winner disagreements; selected-distance maximum difference was 3.6e-13 km. A full-data spherical Haversine check changes one assignment, tract 04013104205:'
s=s.replace(old,new)
s=s.replace('This is metric sensitivity, not a calculation inconsistency. Twenty-eight tracts', 'This is metric sensitivity, not a calculation inconsistency. Ranking by unscaled Euclidean longitude/latitude degrees changes 110/1,765 assignments because degrees are angular and longitude degrees are physically shorter than latitude degrees in Arizona. Twenty-eight tracts')
p.write_text(s)
statepath=w/'skill_task_state.json';d=json.loads(statepath.read_text());d['verified_evidence']['independent_checks']='Independent GeographicLib WGS84 exhaustive comparison on 40 spread tracts (all 1,604 destinations each): no winner differences; maximum selected-distance difference 3.6e-13 km. Full-dataset Haversine differs on one close pair; raw unscaled degree ranking differs on 110 tracts.';d['completed_operations'].append('Independently validated sampled exhaustive rankings/distances with GeographicLib; updated regression test to use independent implementation.')
statepath.write_text(json.dumps(d,indent=2))
print('words',len(s.split()))
r=subprocess.run([sys.executable,'-m','pytest','-q'],cwd=w,capture_output=True,text=True);print(r.returncode,r.stdout,r.stderr)
print(s.splitlines()[4])