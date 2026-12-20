"""Offline subprocess/scheduling tests; no specialized agents or APIs are called."""
import contextlib
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import run_manual_experiments as runner


FAKE = '''import argparse,json,time,os,sys
from pathlib import Path
p=argparse.ArgumentParser()
for name in ['data-dir','output-dir','model','question','incident-id','reasoning-effort','effort']:
    p.add_argument('--'+name)
a=p.parse_args()
start=time.time()
if a.question=='SLEEP': time.sleep(5)
if a.question=='FAIL':
    print('diagnostic '+os.getenv('OPENAI_API_KEY',''),file=sys.stderr)
    raise SystemExit(3)
time.sleep(0.15)
out=Path(a.output_dir)/'native_run'
out.mkdir(parents=True)
(out/'artifact.json').write_text(json.dumps({'start':start,'end':time.time(),'prompt':a.question}))
print('Model answer to '+a.question)
print('\\nRun artifacts: '+str(out))
'''


class RunnerTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.benchmark = self.root / 'Agent-builder' / 'Benchmark'
        for specialty, script in runner.AGENTS.items():
            path = self.root / 'Specialized Agents' / script
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(FAKE)
            for i in range(1, 6):
                q = self.benchmark / specialty / f'Question_{i:02d}'
                (q / 'inputs').mkdir(parents=True)
                (q / 'question.txt').write_text(f'{specialty}-{i}')
                (q / 'inputs' / 'test.csv').write_text('id,value\n1,2\n')
        self.patches = [patch.object(runner, 'REPO', self.root),
                        patch.object(runner, 'BENCHMARK', self.benchmark),
                        patch.dict(os.environ, {'OPENAI_API_KEY': 'test-local-secret'})]
        for item in self.patches:
            item.start()
            self.addCleanup(item.stop)

    def test_fifty_isolated_jobs_failures_and_ten_worker_limit(self):
        q = self.benchmark / 'Cartography/Question_01/question.txt'
        q.write_text('FAIL')
        with contextlib.redirect_stdout(io.StringIO()):
            exp = runner.Experiment('fake-test-model')
            exp.prepare()
            self.assertEqual(exp.run(), 1)
        data = json.loads((exp.root / 'status.json').read_text())
        self.assertEqual(data['counts'], {'failed': 1, 'process_completed': 49})
        self.assertEqual(data['workers'], 10)
        failed = Path(exp.tasks['Cartography/Question_01']['output_directory'])
        self.assertFalse((failed / 'response.md').exists())
        self.assertIn('[REDACTED_API_KEY]', (failed / 'stderr.log').read_text())
        self.assertNotIn('test-local-secret', (failed / 'stderr.log').read_text())
        events = []
        for key, task in exp.tasks.items():
            out = Path(task['output_directory'])
            self.assertTrue((out / 'result.json').is_file())
            result = json.loads((out / 'result.json').read_text())
            self.assertIsNone(result['question_solved'])
            self.assertEqual(result['changed_input_files'], [])
            if key == 'Cartography/Question_01':
                continue
            self.assertTrue((out / 'response.md').read_text().startswith('Model answer to '))
            self.assertNotIn('Run artifacts:', (out / 'response.md').read_text())
            artifact = json.loads((out / 'artifacts/native_run/artifact.json').read_text())
            self.assertEqual(artifact['prompt'], Path(task['question_file']).read_text())
            events.extend([(artifact['start'], 1), (artifact['end'], -1)])
        active = peak = 0
        for _, change in sorted(events):
            active += change
            peak = max(peak, active)
        self.assertGreater(peak, 1)
        self.assertLessEqual(peak, 10)
        self.assertEqual(active, 0)

    def test_timeout_preserves_a_failure_record(self):
        (self.benchmark / 'Cartography/Question_01/question.txt').write_text('SLEEP')
        with contextlib.redirect_stdout(io.StringIO()):
            exp = runner.Experiment('fake-test-model', timeout=0.1)
            exp.prepare()
            exp.run_question('Cartography/Question_01')
        task = exp.tasks['Cartography/Question_01']
        self.assertEqual(task['execution_status'], 'timed_out')
        self.assertFalse(task['response_saved'])
        self.assertTrue((Path(task['output_directory']) / 'result.json').is_file())

    def test_spatial_cli_header_and_multiline_answer(self):
        stdout = ('Run ID: run_1\nOutput directory: /tmp/run\n'
                  'Approved datasets: {"datasets": []}\n\n'
                  'Paragraph one.\n\nParagraph two.\n')
        self.assertEqual(runner.final_text(stdout), 'Paragraph one.\n\nParagraph two.')

    def test_selected_specialty_plans_only_five_questions(self):
        with contextlib.redirect_stdout(io.StringIO()):
            exp = runner.Experiment('fake-test-model', specialties=['Hydrology'])
            exp.prepare()
        self.assertEqual(len(exp.tasks), 5)
        self.assertTrue(all(k.startswith('Hydrology/') for k in exp.tasks))
        self.assertEqual(json.loads((exp.root / 'status.json').read_text())['workers'], 1)

    def test_ten_selected_questions_skip_completed_questions(self):
        selected = ([f'Cartography/Question_{i:02d}' for i in [2, 3, 4, 5]]
                    + [f'Spatial_Analysis/Question_{i:02d}' for i in [1, 3, 4]]
                    + [f'Spatial_Modeling/Question_{i:02d}' for i in [1, 2, 3]])
        with contextlib.redirect_stdout(io.StringIO()):
            exp = runner.Experiment('fake-test-model', tasks=selected, workers=10)
            exp.prepare()
            self.assertEqual(set(exp.tasks), set(selected))
            self.assertEqual(exp.workers, 10)
            self.assertEqual(exp.run(), 0)
        self.assertEqual(len(list(self.benchmark.glob('*/Question_*/Manual Specilized Agent/*/result.json'))), 10)
        for task in exp.tasks.values():
            self.assertEqual(task['execution_status'], 'process_completed')
        self.assertFalse((self.benchmark / 'Cartography/Question_01/Manual Specilized Agent').exists())


if __name__ == '__main__':
    unittest.main()
