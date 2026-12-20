#!/usr/bin/env python3
"""Consolidate no-policy evaluation attempts and verify their execution records."""
import argparse
from collections import Counter
from datetime import datetime
import json
import os
from pathlib import Path
from urllib.parse import quote
from run_manual_experiments import sha,write_json

ROOT=Path(__file__).resolve().parent/'no_policy_experiment_runs'


def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--run',required=True);p.add_argument('--retry',action='append',default=[])
 a=p.parse_args()
 if any(Path(x).name!=x for x in [a.run,*a.retry]):p.error('Use run IDs')
 root=ROOT/a.run;selected={};attempts=[];times=[];ids=[];mismatches=[]
 checks={'all_sources_unchanged':True,'all_prior_artifacts_unchanged':True,'same_questions_and_inputs':True,
  'all_medium_luna_100':True,'all_frozen_skills_match':True,'all_inputs_unchanged':True,
  'known_usage_matches_receipts':True,'completed_runs_have_responses':True}
 for run_id in [a.run,*a.retry]:
  directory=ROOT/run_id;status=json.loads((directory/'status.json').read_text())
  if status['experiment_status']!='finished':raise ValueError('Wait for the runs to finish')
  lock=json.loads((directory/'source_lock.json').read_text());comparison=json.loads((directory/'comparison_manifest.json').read_text())
  checks['all_sources_unchanged'] &= all(sha(f)==h for f,h in lock['source_sha256'].items())
  checks['all_prior_artifacts_unchanged'] &= all(sha(f)==h for f,h in comparison['previous_artifact_sha256'].items())
  checks['same_questions_and_inputs'] &= comparison['all_prompts_reused_verbatim'] and comparison['all_supplied_data_hashes_match']
  for key,t in status['tasks'].items():
   out=Path(t['output_directory']);art=out/'artifacts'
   load=lambda name:json.loads((art/name).read_text()) if (art/name).is_file() else {}
   config=load('evaluation_config.json');usage=load('usage.json');result=load('agent_result.json')
   checks['all_medium_luna_100'] &= config.get('model')=='gpt-6-luna' and config.get('reasoning_effort')=='medium' and config.get('maximum_steps')==t['model_turn_limit']==100
   checks['all_frozen_skills_match'] &= sha(config['source_skill'])==config['skill_sha256']==t['skill_sha256']==config['loaded_skill_sha256']
   checks['same_questions_and_inputs'] &= sha(out/'question.txt')==t['question_sha256']==sha(t['question_file']) and config['input_sha256']==t['input_sha256']
   checks['all_inputs_unchanged'] &= all(result.get('integrity',{}).values()) and bool(result.get('integrity')) and not t.get('changed_input_files')
   events=[json.loads(x) for x in (art/'events.jsonl').read_text().splitlines()] if (art/'events.jsonl').exists() else []
   receipts=[e for e in events if e['kind']=='llm_response'];known=[e['usage'] for e in receipts if e.get('usage') is not None]
   checks['known_usage_matches_receipts'] &= sum(u['input_tokens'] for u in known)==usage.get('known_input_tokens') and sum(u['output_tokens'] for u in known)==usage.get('known_output_tokens')
   ids+=usage.get('api_response_ids',[])
   if not usage.get('native_counter_matches_api_receipts'):mismatches.append({'task':key,'run_id':run_id,'status':t['execution_status']})
   response=out/'response.md';completed=t['execution_status']=='process_completed'
   if completed:checks['completed_runs_have_responses'] &= response.is_file() and bool(response.read_text().strip())
   row={'question':key,'run_id':run_id,'execution_status':t['execution_status'],'agent_status':result.get('agent_status'),
    'error':result.get('error'),'output_directory':str(out),'response':str(response) if completed and response.is_file() else None,
    'workspace':str(art/'workspace'),'elapsed_seconds':t.get('elapsed_seconds'),'usage':usage,'question_solved':None}
   attempts.append(row)
   if key not in selected or completed:selected[key]=row
   times +=[(datetime.fromisoformat(t[k]),delta) for k,delta in [('started_at',1),('finished_at',-1)] if t.get(k)]
 active=peak=0
 for _,d in sorted(times):active+=d;peak=max(peak,active)
 checks['ten_worker_limit']=peak<=10 and peak>0
 checks['unique_api_receipts']=len(ids)==len(set(ids))
 checks['fifty_questions']=len(selected)==50
 checks['all_selected_completed']=all(r['execution_status']=='process_completed' for r in selected.values())
 complete=all(r['usage'].get('usage_complete',False) for r in attempts)
 def total(field):return sum(r['usage'].get(field,0) or 0 for r in attempts)
 summary={'condition':'automated_no_policy_specialist','model':'gpt-6-luna','reasoning_effort':'medium','maximum_steps':100,
  'question_count':len(selected),'execution_counts':dict(Counter(r['execution_status'] for r in selected.values())),
  'attempt_count':len(attempts),'retry_attempts':len(attempts)-len(selected),'workers':10,'peak_concurrent_questions':peak,
  'wall_seconds':(max(t for t,d in times)-min(t for t,d in times)).total_seconds(),
  'usage_complete':complete,'input_tokens':total('input_tokens') if complete else None,
  'output_tokens':total('output_tokens') if complete else None,'total_tokens':total('total_tokens') if complete else None,
  'known_input_tokens':total('known_input_tokens'),'known_output_tokens':total('known_output_tokens'),
  'known_total_tokens':total('known_input_tokens')+total('known_output_tokens'),
  'cached_input_tokens':total('cached_input_tokens'),'reasoning_output_tokens':total('reasoning_output_tokens'),
  'llm_calls':total('llm_calls'),'api_receipts':len(ids),'selected_questions':selected,'attempts':attempts,
  'scope':'Execution and accounting only; scientific correctness ungraded. Both construction and evaluation use medium reasoning, whereas the earlier policy-guided condition used high.'}
 write_json(root/'combined_summary.json',summary)
 verification={'passed':all(checks.values()),'checks':checks,'native_counter_mismatches':mismatches,
  'accounting_note':'API receipts are authoritative. Unknown usage remains null; known tokens include failed attempts. Native completed-response counters can exclude incomplete model streams.'}
 write_json(root/'verification.json',verification)
 link=lambda path:quote(os.path.relpath(path,root),safe='/')
 lines=['# Automated no-policy specialists: all 50 questions','',
  f"{len(selected)} questions; {summary['execution_counts'].get('process_completed',0)} final responses; {len(attempts)} attempts, including {summary['retry_attempts']} retries.",'',
  'Model: `gpt-6-luna`; reasoning: **medium**; limit: **100 steps per question**; maximum workers: **10**. Each agent used its frozen no-policy skill and the same archived question and supplied data as the prior automated evaluation. Experience memory was disabled. Cartography Q04 used the archived prompt because the current benchmark prompt has since changed. Earlier result folders were preserved.','',
  '**Scientific correctness is ungraded.** The earlier policy-guided condition used high reasoning, so reasoning effort also differs in this comparison.','',
  '| Specialty | Completed | Questions |','| --- | ---: | --- |']
 for spec in sorted({k.split('/')[0] for k in selected}):
  rows=[selected[f'{spec}/Question_{n:02d}'] for n in range(1,6)];links=[]
  for n,r in enumerate(rows,1):
   target=r['response'] or str(Path(r['output_directory'])/'result.json')
   links.append(f'[Q{n:02d}]({link(target)})')
  lines.append(f"| {spec} | {sum(r['execution_status']=='process_completed' for r in rows)}/5 | {' · '.join(links)} |")
 if complete:lines+=['',f"Total evaluation usage, including retries: **{summary['total_tokens']:,} tokens**."]
 else:lines+=['',f"Complete API usage is unavailable for at least one failed attempt. Known reported usage, including retries: **{summary['known_total_tokens']:,} tokens** ({summary['known_input_tokens']:,} input + {summary['known_output_tokens']:,} output). Full totals remain null; missing usage is not estimated."]
 lines+=['','Cached input and reasoning output are already included; do not add them again. Build tokens are excluded.','','[All attempts and usage](combined_summary.json) · [Verification](verification.json) · [Initial batch details](RESULTS.md)','']
 for run in a.retry:lines +=[f'[Retry details: {run}]({link(ROOT/run/"RESULTS.md")})','']
 (root/'ALL_RESULTS.md').write_text('\n'.join(lines))
 print(json.dumps({k:v for k,v in summary.items() if k not in ['selected_questions','attempts']},indent=2));print(json.dumps(verification,indent=2))
 if not verification['passed']:raise SystemExit(1)


if __name__=='__main__':main()
