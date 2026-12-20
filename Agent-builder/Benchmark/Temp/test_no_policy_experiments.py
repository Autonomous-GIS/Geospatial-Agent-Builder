"""Offline question isolation, archived prompts and ten-worker scheduling."""
import contextlib
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import run_no_policy_experiments as runner
import run_manual_experiments as base

FAKE='''import argparse,json,time,os
from pathlib import Path
MAX_MODEL_TURNS=100
p=argparse.ArgumentParser()
for k in ['question','data-dir','output-dir','model','skill','specialty']:p.add_argument('--'+k)
a=p.parse_args();assert Path(a.skill).read_text()==a.specialty
r=Path(a.output_dir);r.mkdir(parents=True)
t=time.time();time.sleep(.15)
(r/'interval.json').write_text(json.dumps({'start':t,'end':time.time(),'question':a.question,'specialty':a.specialty}))
if a.question=='Public_Health-3':
 print('failure '+os.environ['OPENAI_API_KEY']);raise SystemExit(3)
print('Answer '+a.question)
'''


class NoPolicyTests(unittest.TestCase):
 def test_fifty_jobs_archived_questions_isolation_failures_and_worker_limit(self):
  with tempfile.TemporaryDirectory() as tmp,contextlib.redirect_stdout(io.StringIO()):
   root=Path(tmp);bench=root/'Benchmark';batch=root/'batch';batch.mkdir();prior={};jobs={}
   fake=root/'worker.py';fake.write_text(FAKE)
   for spec,slug in runner.MAPPING.items():
    release=batch/'agents'/slug/'release';release.mkdir(parents=True)
    (release/'SKILL.md').write_text(spec)
    (release/'decision_record.json').write_text(json.dumps({'mode':'skill','review':{'errors':[]},'skill_sha256':runner.sha(release/'SKILL.md'),'baseline':'LLM-directed; no empirical policy lookup or supplied GIScience foundation'}))
    jobs[slug]={'job_directory':str(release.parent)}
    for n in range(1,6):
     key=f'{spec}/Question_{n:02d}';q=bench/key;(q/'inputs').mkdir(parents=True)
     (q/'question.txt').write_text(f'{spec}-{n}');(q/'inputs/x.txt').write_text('supplied data')
     old=root/'prior'/key;(old/'artifacts').mkdir(parents=True)
     (old/'question.txt').write_text(f'{spec}-{n}')
     (old/'response.md').write_text('prior response, never supplied')
     (old/'artifacts/evaluation_config.json').write_text(json.dumps({'input_sha256':{'x.txt':runner.sha(q/'inputs/x.txt')}}))
     prior[key]={'output_directory':str(old),'execution_status':'process_completed'}
   (bench/'Cartography/Question_04/question.txt').write_text('Changed prompt, do not use')
   previous=root/'previous.json';previous.write_text(json.dumps({'selected_questions':prior}))
   (batch/'status.json').write_text(json.dumps({'phase':'finished','counts':{'published':10},'jobs':jobs}))
   with patch.object(base,'BENCHMARK',bench),patch.object(runner,'WORKER',fake),patch.object(runner,'PREVIOUS',previous),patch.dict(os.environ,{'OPENAI_API_KEY':'fake-local-secret'}):
    exp=runner.NoPolicyExperiment(batch,workers=10,timeout=10);exp.prepare();self.assertEqual(exp.run(),1)
   state=json.loads((exp.root/'status.json').read_text());self.assertEqual(state['counts'],{'process_completed':49,'failed':1})
   self.assertEqual(state['reasoning_effort'],'medium');self.assertEqual(state['maximum_steps'],100)
   events=[]
   for key,t in state['tasks'].items():
    self.assertIn('/Automated No-Policy Specilized Agent/',t['output_directory'])
    self.assertEqual(t['model_turn_limit'],100)
    p=Path(t['output_directory']);j=json.loads((p/'artifacts/interval.json').read_text())
    self.assertEqual(j['question'],Path(prior[key]['output_directory'],'question.txt').read_text())
    events +=[(j['start'],1),(j['end'],-1)]
   active=peak=0
   for _,d in sorted(events):active+=d;peak=max(peak,active)
   self.assertEqual(peak,10)
   failed=Path(state['tasks']['Public_Health/Question_03']['output_directory'])
   self.assertFalse((failed/'response.md').exists());self.assertNotIn('fake-local-secret',(failed/'stdout.log').read_text())
   comparison=json.loads((exp.root/'comparison_manifest.json').read_text())
   self.assertEqual(comparison['current_prompt_differences_handled_by_using_archives'],['Cartography/Question_04'])


if __name__=='__main__':unittest.main()
