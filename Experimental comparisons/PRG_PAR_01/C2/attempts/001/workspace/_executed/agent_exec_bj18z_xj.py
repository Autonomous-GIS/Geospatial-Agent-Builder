import os,pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'nearest_hospital.py'
s=p.read_text().replace('are resolved by the numerically\n    lexicographically lowest hospital_id', 'are resolved by lexicographically\n    lowest stringified hospital_id')
p.write_text(s)
# Verify expected deliverables are present and nonempty.
w=p.parent
for n in ['nearest_hospital.py','king_nearest_hospital.csv','test_nearest.py']:
 q=w/n; print(n,q.stat().st_size)
