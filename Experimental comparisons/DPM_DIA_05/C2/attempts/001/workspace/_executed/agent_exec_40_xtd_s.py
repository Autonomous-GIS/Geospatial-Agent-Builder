from pathlib import Path
import os
W=Path(os.environ['AGENT_WORKSPACE']); p=W/'analysis.py'; s=p.read_text()
s=s.replace("king['length_m'] = length_ft * 0.3048", "# EPSG:2926 uses US survey feet; convert with exact US survey foot definition.\nking['length_m'] = length_ft * (1200.0 / 3937.0)")
p.write_text(s)
n=W/'decision_note.md'; t=n.read_text().replace('**15,157.70 mi**','**15,157.73 statute mi**').replace('**14,985.97 mi**','**14,986.00 statute mi**').replace('**171.73 mi**','**171.73 statute mi**').replace('record-summed length is **15,157.73 statute mi**.','record-summed length is **15,157.73 statute mi**.')
# avoid accidental survey miles ambiguity; append conversion clarification.
t=t.replace('At EPSG:2926 (Washington South, US survey feet), record-summed length', 'At EPSG:2926 (Washington South, US survey feet; converted with the exact US survey-foot factor to statute miles), record-summed length')
n.write_text(t)
print('patched length conversion and note')