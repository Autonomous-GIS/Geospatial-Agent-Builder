from pathlib import Path
import os,json
w=Path(os.environ['AGENT_WORKSPACE']); p=w/'map_review.md'; s=p.read_text().replace('5.7×10⁻⁷','6.2×10⁻⁷'); p.write_text(s)
sp=w/'skill_task_state.json'; state=json.loads(sp.read_text()); state['validation_gates']['rate_recalculation_and_distribution']='passed on final deduplicated data: 39 unique tracts; positive denominator and measure; CSV density recomputation within 6.2e-7; density/total rank correlation approximately -0.739; quintile cross-tab reviewed.'; sp.write_text(json.dumps(state,indent=2)); print('corrected final check')