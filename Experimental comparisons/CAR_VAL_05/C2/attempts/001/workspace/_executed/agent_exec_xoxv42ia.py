from pathlib import Path
import os,json
p=Path(os.environ['AGENT_WORKSPACE'])/'skill_task_state.json'; s=json.loads(p.read_text())
s['definitions']['source_observation_grain']='site + POC + date + sample_duration; same site/POC/date can include both 1 HOUR and 24-hour rows. Selected 24-hour rows have no repeated POC-day in this input.'
s['definitions']['summary']='Equal-weight site-year mean: average eligible 24-hour reported values across POCs within each site-day, then average available site-days. Eligible data contain at most one retained row per POC/site-day.'
s['verified_evidence'].append({'observation':'Among retained daily-scale records, no site/POC/date has more than one row; averaging records within site-day therefore gives equal weight to each POC for these inputs.','provenance':'Recomputed check on pm25_daily.csv; analysis.py assertion'})
s['completed_operations'].append('Final validation confirmed PNG dimensions, 50-row unique-key CSV, all county_match values true, complete concentrations, and 296-word note.')
s['unresolved_assumptions']=["CSV lacks an explicit CRS; coordinates interpreted as lon/lat based on schema values and consistent CRS84 county overlay. County match is not independent location ground truth.","24-HR BLK AVG and 24 HOUR chosen as daily-scale statistics; 1 HOUR excluded. Annual site means average available days only; incomplete coverage may affect comparison."]
s['next_action']='None; deliver requested outputs with validation and geographic interpretation limits.'
p.write_text(json.dumps(s,indent=2)); print('updated state')