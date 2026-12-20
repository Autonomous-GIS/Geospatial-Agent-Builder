from pathlib import Path
import os,json
w=Path(os.environ['AGENT_WORKSPACE'])
p=w/'decision_note.md'; s=p.read_text()
s=s.replace('Thus the estimated annual network mean is slightly higher in Harris, but the contrast is small and should not be read as a strong or universal difference. The paired daily difference is positive on only about 59% of dates, and site means overlap.','Thus the estimated annual network mean is slightly higher in Harris, but the contrast is small and should not be read as a strong or universal difference. The paired daily difference is positive on only about 59% of dates, and site means overlap. Harris has unusually high reported values on Jan 1 (maximum 103.1 μg/m³); these are retained, not presumed erroneous. Omitting that date as an influence check reduces the eligible equal-site difference to +0.37 μg/m³, without reversing its direction.')
p.write_text(s)
print('words',len(s.split()))
sp=w/'skill_task_state.json'; state=json.loads(sp.read_text()); state['verified_evidence']['jan1_primary_max_ug_m3_harris']=103.1; state['verified_evidence']['equal_site_difference_excluding_jan1_ug_m3']=0.369409; state['completed_operations'].append('Checked the high primary-channel Jan 1 readings; preserved them in the primary estimate and added a date-exclusion influence diagnostic.'); sp.write_text(json.dumps(state,indent=2))
