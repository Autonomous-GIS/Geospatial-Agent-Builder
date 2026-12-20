import os,json,py_compile,csv
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
py_compile.compile(str(w/'analysis.py'),doraise=True)
st=json.loads((w/'skill_task_state.json').read_text())
st['completed_operations'] += [
 'Independently recomputed county class counts using Rasterio masked crop and confirmed exact per-class agreement with results.csv.',
 'Ran synthetic checks retaining valid zero, negative/sparse integer codes, honoring nodata, checking center inclusion, and returning an explicit N=0 record with undefined percentage for a fully masked county.',
 'Compiled analysis.py and re-ran production output after validation-driven robustness improvement.'
]
st['validation_gates']['class_counts_sum_to_valid_cells']=True
st['validation_gates']['percentages_sum_to_100']=True
st['validation_gates']['outputs_written_and_reopened']=True
st['next_action']='Complete; requested deliverables are verified.'
(w/'skill_task_state.json').write_text(json.dumps(st,indent=2))
note=(w/'decision_note.md').read_text()
print('pycompile passed; note words',len(note.split()))
print('deliverables',[f'{p.name} ({p.stat().st_size} bytes)' for p in [w/'results.csv',w/'decision_note.md',w/'analysis.py']])
