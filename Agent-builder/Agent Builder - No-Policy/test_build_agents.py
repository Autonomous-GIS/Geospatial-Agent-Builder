"""Offline no-policy batch scheduling, import isolation and measurement checks."""
import contextlib
import io
import json
import os
from pathlib import Path
import tempfile
import time
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import build_agents as runner
import measured_build_worker as worker
from build_metrics import UsageRecorder, usage_report

FAKE = '''import argparse,json,os,time
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('--request');p.add_argument('--job-dir');p.add_argument('--max-steps')
a=p.parse_args();assert a.max_steps=='100'
r=Path(a.job_dir);r.mkdir(parents=True)
start=time.time();time.sleep(0.15)
(r/'interval.json').write_text(json.dumps({'start':start,'end':time.time(),'request':a.request}))
if 'Public Health' in a.request:
    print('failure '+os.environ.get('OPENAI_API_KEY',''));raise SystemExit(3)
out=r/'release';out.mkdir()
(r/'status.json').write_text(json.dumps({'phase':'published','output':str(out),
'verification':{'passed':True,'mode':'skill','provisional':True,'accepted_sources':0},'usage':{}}))
'''


class BatchTests(unittest.TestCase):
    def test_ten_requests_match_previous_published_requests(self):
        items=runner.requests()
        self.assertEqual(len(items),10)
        self.assertEqual(items[0]['specialty'],'Cartography')
        self.assertEqual([x['request'] for x in items],runner.REQUEST_FILE.read_text().splitlines())
        for item in items:
            self.assertEqual(item['request'],f"Build a GIS agent specializing in {item['specialty']}.")

    def test_measured_worker_imports_only_baseline_builder(self):
        import sys
        self.assertEqual(Path(sys.modules[worker.AgentBuilder.__module__].__file__).resolve(),runner.HERE/'builder.py')
        self.assertNotIn('pilot_build',sys.modules)
        self.assertFalse((runner.HERE/'policies.json').exists())

    def test_ten_jobs_three_slots_failed_job_does_not_stop_queue(self):
        with tempfile.TemporaryDirectory() as tmp,contextlib.redirect_stdout(io.StringIO()):
            fake=Path(tmp)/'fake.py';fake.write_text(FAKE)
            with patch.object(runner,'WORKER',fake),patch.dict(os.environ,{'OPENAI_API_KEY':'fake-test-secret'}):
                batch=runner.Batch(Path(tmp)/'batch',workers=3,timeout=10)
                self.assertEqual(batch.run(),1)
            state=json.loads((batch.root/'status.json').read_text())
            self.assertEqual(state['counts'],{'published':9,'failed':1})
            self.assertEqual(state['maximum_steps'],100)
            self.assertEqual(state['reasoning_effort'],'medium')
            self.assertEqual(state['condition'],'automated_no_policy_specialist')
            intervals=[]
            for job in state['jobs'].values():
                receipt=json.loads((Path(job['job_directory'])/'interval.json').read_text())
                self.assertEqual(receipt['request'],job['request'])
                intervals.extend([(receipt['start'],1),(receipt['end'],-1)])
            active=peak=0
            for _,delta in sorted(intervals):active+=delta;peak=max(peak,active)
            self.assertEqual(peak,3)
            stdout=(batch.root/'logs/public_health/stdout.log').read_text()
            self.assertNotIn('fake-test-secret',stdout)
            self.assertIn('[REDACTED_API_KEY]',stdout)

    def test_receipts_are_counted_without_adding_cached_or_reasoning_twice(self):
        with tempfile.TemporaryDirectory() as tmp,contextlib.redirect_stdout(io.StringIO()):
            r=UsageRecorder(Path(tmp)/'events.jsonl','builder')
            usage={'input_tokens':100,'output_tokens':20,'total_tokens':120,
                   'input_tokens_details':{'cached_tokens':75},'output_tokens_details':{'reasoning_tokens':10}}
            r.emit('llm_start',role='builder',model='gpt-6-luna',input='discard this')
            response=SimpleNamespace(id='receipt1',status='completed',output=[],usage=usage)
            r.response(response,time.monotonic(),'builder')
            r.response(response,time.monotonic(),'builder')
            agent=SimpleNamespace(model='gpt-6-luna',reasoning_effort='high',max_steps=100,total_input_tokens=100,total_output_tokens=20)
            report=usage_report(r,agent,1)
            self.assertEqual(report['total_tokens'],120)
            self.assertEqual(report['llm_calls'],1)
            self.assertEqual(report['cached_input_tokens'],75)
            self.assertEqual(report['reasoning_output_tokens'],10)
            self.assertNotIn('discard this',(Path(tmp)/'events.jsonl').read_text())
            r.emit('llm_start',role='builder',model='gpt-6-luna')
            self.assertFalse(usage_report(r,agent,1)['usage_complete'])


if __name__=='__main__':unittest.main()
