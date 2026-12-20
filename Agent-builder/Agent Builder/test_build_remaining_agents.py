"""Offline subprocess tests for the nine-build queue; no models or research."""
import contextlib
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import build_remaining_agents as runner


FAKE = '''import argparse,json,os,sys,time
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('--request');p.add_argument('--job-dir');p.add_argument('--max-steps')
a=p.parse_args();root=Path(a.job_dir);root.mkdir(parents=True)
start=time.time();time.sleep(0.12)
(root/'interval.json').write_text(json.dumps({'start':start,'end':time.time(),'request':a.request}))
if os.getenv('FAKE_FAIL') and 'Public Health' in a.request:
    print('failed '+os.environ.get('OPENAI_API_KEY',''),file=sys.stderr);raise SystemExit(3)
out=root/'release';out.mkdir();(out/'SKILL.md').write_text('Fake offline fixture')
(root/'status.json').write_text(json.dumps({'phase':'published','output':str(out),'verification':{'passed':True,'mode':'skill','provisional':False,'accepted_sources':0},'usage':{'input_tokens':1,'output_tokens':1,'total_tokens':2}}))
'''


class QueueTests(unittest.TestCase):
    def test_nine_role_only_jobs_three_slots_and_failure_isolation(self):
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()):
            parent = Path(temp)
            worker = parent / 'worker.py';worker.write_text(FAKE)
            with patch.object(runner, 'WORKER', worker), patch.dict(os.environ, {
                    'OPENAI_API_KEY': 'fake-local-secret', 'FAKE_FAIL': '1'}):
                batch = runner.Batch(parent / 'batch', workers=3, timeout=10)
                self.assertEqual(len(batch.jobs), 9)
                self.assertNotIn('Cartography', [x['specialty'] for x in batch.jobs.values()])
                self.assertEqual(batch.run(), 1)
            status = json.loads((batch.root / 'status.json').read_text())
            self.assertEqual(status['counts'], {'published': 8, 'failed': 1})
            self.assertEqual(status['workers'], 3)
            intervals = []
            for job in batch.jobs.values():
                p = Path(job['job_directory'])
                interval = json.loads((p / 'interval.json').read_text())
                self.assertEqual(interval['request'], f"Build a GIS agent specializing in {job['specialty']}.")
                intervals.extend([(interval['start'], 1), (interval['end'], -1)])
            active = peak = 0
            for _, delta in sorted(intervals):
                active += delta;peak = max(active, peak)
            self.assertGreater(peak, 1)
            self.assertLessEqual(peak, 3)
            self.assertEqual(active, 0)
            stderr = (batch.root / 'logs/public_health/stderr.log').read_text()
            self.assertIn('[REDACTED_API_KEY]', stderr)
            self.assertNotIn('fake-local-secret', stderr)


if __name__ == '__main__':
    unittest.main()
