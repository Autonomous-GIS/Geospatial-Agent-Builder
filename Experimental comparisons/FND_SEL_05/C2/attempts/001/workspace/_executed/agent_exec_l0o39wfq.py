import os,json
ws=os.environ['AGENT_WORKSPACE']; p=ws+'/decision_note.md'; s=open(p).read();
s=s.replace('The outputs provide nearest straight-line distance; counts of OPEN sites within 5/10/15 km; known-bed sums, known-bed facilities and unknown-bed counts; known beds per 1,000; and a general-acute-care subset, for 495 King County tracts.', 'All recorded OPEN facility types contribute to the primary count and bed sum; general acute care is also provided as a subset. The outputs provide nearest straight-line distance; counts of OPEN sites within 5/10/15 km; known-bed sums, known-bed facilities and unknown-bed counts; and known beds per 1,000, for 495 King County tracts.')
open(p,'w').write(s)
statep=ws+'/skill_task_state.json'; q=json.load(open(statep));
q['verified_evidence'].append('Re-ran analysis.py successfully; independently recomputed tract 53033032604 10-km count (1), known beds (25), and ratio (4.41696 per 1,000); all nearest hospitals for King tracts are WA records.')
q['validation_gates']['script_rerun_success']=True
q['validation_gates']['independent_metric_spot_check']=True
q['validation_gates']['note_word_count']=len(s.split())
open(statep,'w').write(json.dumps(q,indent=2))
print('note words',len(s.split()))