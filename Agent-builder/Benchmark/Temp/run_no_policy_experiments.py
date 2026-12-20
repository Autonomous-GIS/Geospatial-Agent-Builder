#!/usr/bin/env python3
"""Evaluate ten frozen no-policy skills on the same fifty prior automated questions."""
import argparse
import json
import os
from pathlib import Path
import shutil
import signal
from dotenv import load_dotenv
from run_manual_experiments import Experiment, REPO, sha, write_json

HERE=Path(__file__).resolve().parent
WORKER=HERE/'no_policy_agent_worker.py'
MAPPING={'Cartography':'cartography','Data_Management':'gis_data_management',
 'Spatial_Analysis':'spatial_analysis','Spatial_Modeling':'spatial_modeling','Web_GIS':'web_gis',
 'Urban_Planning':'urban_planning','Hydrology':'hydrology','Environmental_Science':'environmental_science',
 'Public_Health':'public_health','Disaster_Management':'disaster_management'}
ALL_TASKS=[f'{s}/Question_{n:02d}' for n in range(1,6) for s in MAPPING]
PREVIOUS=HERE/'automated_experiment_runs/20261112T161549Z_b5050ed8/combined_summary.json'


class NoPolicyExperiment(Experiment):
 def __init__(self,batch,workers=10,timeout=7200,tasks=None):
  self.batch=Path(batch).resolve(strict=True)
  state=json.loads((self.batch/'status.json').read_text())
  if state['phase']!='finished' or state['counts']!={'published':10}:raise ValueError('Require ten published no-policy releases')
  self.releases={}
  for specialty,slug in MAPPING.items():
   release=Path(state['jobs'][slug]['job_directory'])/'release'
   d=json.loads((release/'decision_record.json').read_text())
   if (d.get('baseline')!='LLM-directed; no empirical policy lookup or supplied GIScience foundation'
       or d['mode']!='skill' or d['review']['errors'] or sha(release/'SKILL.md')!=d['skill_sha256']):raise ValueError(f'Invalid no-policy release: {specialty}')
   self.releases[specialty]=release
  self.previous=json.loads(PREVIOUS.read_text())['selected_questions']
  selected=ALL_TASKS if tasks is None else list(dict.fromkeys(tasks))
  if not selected or any(k not in ALL_TASKS for k in selected):raise ValueError('Invalid question selection')
  super().__init__('gpt-6-luna',timeout=timeout,tasks=selected,workers=workers,
   output_name='Automated No-Policy Specilized Agent',run_group='no_policy_experiment_runs')

 def snapshot(self,status='running'):
  super().snapshot(status)
  path=self.root/'status.json';record=json.loads(path.read_text())
  record.update(condition='automated_no_policy_specialist',reasoning_effort='medium',maximum_steps=100)
  write_json(path,record)

 def agent_script(self,specialty):return WORKER

 def extra_arguments(self,key):
  specialty=key.split('/')[0]
  return ['--skill',str(self.root/'frozen_builds'/specialty/'SKILL.md'),'--specialty',specialty]

 def prepare(self):
  for specialty,release in self.releases.items():
   frozen=self.root/'frozen_builds'/specialty;frozen.mkdir(parents=True)
   for name in ['SKILL.md','decision_record.json']:shutil.copy2(release/name,frozen/name)
  super().prepare()
  prior_hashes={};differences=[]
  for key,task in self.tasks.items():
   old=Path(self.previous[key]['output_directory'])
   prompt=old/'question.txt';config=json.loads((old/'artifacts/evaluation_config.json').read_text())
   if self.previous[key]['execution_status']!='process_completed':raise ValueError(f'Prior run incomplete: {key}')
   if task['input_sha256']!=config['input_sha256']:raise ValueError(f'Supplied data changed since prior evaluation: {key}')
   if task['question_sha256']!=sha(prompt):differences.append(key)
   if task['model_turn_limit']!=100:raise ValueError('Expected 100 steps per question')
   specialty=key.split('/')[0];skill=self.root/'frozen_builds'/specialty/'SKILL.md'
   task.update(question_file=str(prompt),question_sha256=sha(prompt),
    condition='automated_no_policy_specialist',frozen_skill=str(skill),skill_sha256=sha(skill),
    source_release=str(self.releases[specialty]),reasoning_effort='medium',experience_enabled=False,
    base_agent_sha256=sha(REPO/'Agent-builder/Base agent/general_agent.py'),
    prompt_source='Archived exact question from the previous automated evaluation',
    supplied_data_matches_previous_evaluation=True)
   for name in ['question.txt','response.md','result.json','artifacts/evaluation_config.json','artifacts/usage.json']:
    p=old/name
    if p.is_file():prior_hashes[str(p)]=sha(p)
  write_json(self.root/'comparison_manifest.json',{'previous_summary':str(PREVIOUS),
   'previous_artifact_sha256':prior_hashes,'all_prompts_reused_verbatim':True,
   'current_prompt_differences_handled_by_using_archives':differences,
   'all_supplied_data_hashes_match':True,
   'reasoning_comparison':'Medium for this condition; prior policy-guided evaluation used high. Both skill construction and evaluation reasoning differ.'})
  sources=[WORKER,Path(__file__).resolve(),HERE/'run_manual_experiments.py',
   REPO/'Agent-builder/Base agent/general_agent.py',REPO/'Agent-builder/Base agent/agent_runtime.py',
   REPO/'Agent-builder/Agent Builder - No-Policy/build_metrics.py']
  write_json(self.root/'source_lock.json',{'source_sha256':{str(p):sha(p) for p in sources},
   'batch_directory':str(self.batch),'condition':'automated_no_policy_specialist',
   'model':'gpt-6-luna','reasoning_effort':'medium','maximum_steps':100,'workers':self.workers})
  self.snapshot('prepared')


def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--build-batch',type=Path,required=True)
 p.add_argument('--workers',type=int,default=10)
 p.add_argument('--timeout',type=int,default=7200)
 p.add_argument('--task',action='append',choices=ALL_TASKS)
 p.add_argument('--dry-run',action='store_true')
 a=p.parse_args()
 if not 1<=a.workers<=10 or a.timeout<=0:p.error('Use 1–10 workers and positive timeout')
 load_dotenv(REPO/'.env',override=False)
 if not a.dry_run and not os.environ.get('OPENAI_API_KEY'):p.error('Missing OPENAI_API_KEY')
 exp=NoPolicyExperiment(a.build_batch,a.workers,a.timeout,a.task)
 for sig in [signal.SIGINT,signal.SIGTERM]:signal.signal(sig,lambda *_:exp.stop.set())
 exp.prepare()
 print('No-policy experiment directory:',exp.root,flush=True)
 print(f'{len(exp.tasks)} questions | workers: {exp.workers} | steps: 100 | gpt-6-luna | medium reasoning',flush=True)
 if a.dry_run:exp.snapshot('dry_run');return 0
 return exp.run()


if __name__=='__main__':raise SystemExit(main())
