#!/usr/bin/env python3
"""Index all 50 questions, preserving failed attempts and their usage."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
from urllib.parse import quote


def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--run-dir',type=Path,required=True)
 p.add_argument('--retry-dir',type=Path,action='append',default=[])
 a=p.parse_args();root=a.run_dir.resolve()
 cart=json.loads((root/'existing_cartography.json').read_text())
 roots=[Path(cart['run_directory']),root]+[r.resolve() for r in a.retry_dir]
 selected={};attempts=[];ids=[]
 for run in roots:
  status=json.loads((run/'status.json').read_text())
  if status['experiment_status']!='finished':raise ValueError('Wait for all runs to finish')
  for key,t in status['tasks'].items():
   out=Path(t['output_directory']);f=out/'artifacts/usage.json';u=json.loads(f.read_text()) if f.exists() else {}
   row={'question':key,'run_id':status['run_id'],'execution_status':t['execution_status'],'output_directory':str(out),'usage':u,'question_solved':None}
   attempts.append(row);ids+=u.get('api_response_ids',[])
   if key not in selected or t['execution_status']=='process_completed':selected[key]=row
 assert len(selected)==50 and len(set(ids))==len(ids)
 complete=all(r['usage'].get('usage_complete',False) for r in attempts)
 def total(field,rows=attempts):return sum(r['usage'].get(field,0) or 0 for r in rows)
 new=[r for r in attempts if r['run_id']!=roots[0].name]
 summary={'question_count':len(selected),'execution_counts':dict(Counter(r['execution_status'] for r in selected.values())),
   'attempt_count':len(attempts),'retry_attempts':len(attempts)-50,'usage_complete':complete,
   'input_tokens':total('input_tokens') if complete else None,'output_tokens':total('output_tokens') if complete else None,
   'total_tokens':total('total_tokens') if complete else None,
   'new_evaluation_total_tokens':total('total_tokens',new) if complete else None,
   'llm_calls':total('llm_calls'),'maximum_steps':100,'requested_workers':10,
   'selected_questions':selected,'attempts':attempts,
   'scope':'Scientific correctness ungraded. Tokens include failed attempts and retries; build tokens excluded.'}
 (root/'combined_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
 link=lambda path:quote(os.path.relpath(path,root),safe='/')
 lines=['# Automated specialists: all 50 questions','',
  f"{len(selected)} questions across ten specialties; {summary['execution_counts'].get('process_completed',0)} completed final responses.",'',
  'The five earlier Cartography evaluations are preserved. The remaining 45 questions used a queue of ten workers. Every question used its corresponding frozen builder skill, supplied inputs and unchanged prompt, with a 100-step limit. Experience memory was disabled. Model: `gpt-6-luna`, reasoning: `high`.', '',
  '**Execution completion does not grade scientific correctness.** Construction limitations remain in the frozen decision records. Failed attempts and their token receipts are retained.', '',
  '| Specialty | Completed | Questions |','| --- | ---: | --- |']
 for specialty in sorted({k.split('/')[0] for k in selected}):
  rows=[selected[f'{specialty}/Question_{n:02d}'] for n in range(1,6)]
  links=[]
  for n,r in enumerate(rows,1):
   out=Path(r['output_directory']);target=out/'response.md' if (out/'response.md').exists() else out/'result.json'
   links.append(f'[Q{n:02d}]({link(target)})')
  lines.append(f"| {specialty} | {sum(r['execution_status']=='process_completed' for r in rows)}/5 | {' · '.join(links)} |")
 if complete:lines+=['',f"New evaluation usage, including retries: **{summary['new_evaluation_total_tokens']:,} tokens**. All 50 questions including prior Cartography and all attempts: **{summary['total_tokens']:,} tokens** ({summary['input_tokens']:,} input + {summary['output_tokens']:,} output). Cached input and reasoning output are already included."]
 lines+=['',f"Total attempts: {len(attempts)}; retry attempts: {len(attempts)-50}.", '', '[Full summary and all attempts](combined_summary.json) · [Initial 45-question batch](RESULTS.md)', '']
 for run in roots[2:]:lines += [f'[Retry results: {run.name}]({link(run / "RESULTS.md")})','']
 (root/'ALL_RESULTS.md').write_text('\n'.join(lines))
 print(json.dumps({k:v for k,v in summary.items() if k not in ['selected_questions','attempts']},indent=2))


if __name__=='__main__':main()
