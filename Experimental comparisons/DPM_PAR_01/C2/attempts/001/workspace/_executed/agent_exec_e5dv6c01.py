import os,pathlib
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
p=w/'sampling_policy.md'; s=p.read_text(); s=s.replace('the `24 HOUR` stratum covers 19 sites in 12 counties, a subset/narrower spatial footprint.','the `24 HOUR` stratum covers 19 sites in 12 of those 32 counties, a narrower county footprint.')
p.write_text(s)
t=w/'_summary_temp.csv'
if t.exists(): t.unlink()
for name in ['pa_pm25_analysis.csv','sampling_policy.md','skill_task_state.json']:
 q=w/name; print(name,q.stat().st_size)
