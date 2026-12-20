import json,os
from pathlib import Path
f=Path(os.environ['AGENT_WORKSPACE'])/'skill_task_state.json'; d=json.loads(f.read_text())
d['evidence']['verified_results']['asthma_estimate_interval_audit']={'parsed_tract_95ci_n':2231,'median_width_pp':2.1,'mean_width_pp':2.039,'range_width_pp':[1.0,3.7],'note':'Point-estimate correlation/quintile analysis did not propagate these tract-level interval uncertainties.'}
d['completed_operations'].append('parsed asthma 95% confidence-interval field and summarized widths')
f.write_text(json.dumps(d,indent=2));print('updated')