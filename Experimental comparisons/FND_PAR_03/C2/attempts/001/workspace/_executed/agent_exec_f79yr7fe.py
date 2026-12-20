from pathlib import Path
import os,json
ws=Path(os.environ['AGENT_WORKSPACE'])
p=ws/'assumptions.md'; s=p.read_text(); s=s.replace('primary scores and ranks matched the tabular calculations. No repairs, drops, or component explosions were applied.','primary scores and ranks matched the tabular calculations. Analytical square (10 × 10), rectangle (10 × 2), and hole cases were checked against their expected area/perimeter/shape behavior. No repairs, drops, or component explosions were applied.')
p.write_text(s)
p=ws/'skill_task_state.json'; d=json.loads(p.read_text()); d['validation_gates']['analytic_square_rectangle_hole_tests']=True; d['completed_operations'].append('verified analytical square, rectangle, and hole cases and independently reconstructed scenario ranks'); p.write_text(json.dumps(d,indent=2))
print('updated documentation and validation record')