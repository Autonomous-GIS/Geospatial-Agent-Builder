"""Offline tests for exact pilot token accounting; no API requests."""
import contextlib
import io
from pathlib import Path
import tempfile
import time
from types import SimpleNamespace
import unittest

from pilot_build import UsageRecorder, usage_report


class AccountingTests(unittest.TestCase):
    def test_totals_and_breakdowns_are_not_double_counted(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            recorder = UsageRecorder(Path(tmp) / 'events.jsonl', 'test')
            for i, (inputs, outputs, cached, reasoning) in enumerate([(100, 20, 80, 10), (120, 30, 100, 15)]):
                recorder.emit('llm_start', model='fake', role='test', input='not persisted')
                response = SimpleNamespace(id=f'test_{i}', status='completed', output=[], usage={
                    'input_tokens': inputs, 'output_tokens': outputs, 'total_tokens': inputs + outputs,
                    'input_tokens_details': {'cached_tokens': cached},
                    'output_tokens_details': {'reasoning_tokens': reasoning}})
                recorder.response(response, time.monotonic(), 'test')
                recorder.response(response, time.monotonic(), 'test')  # Duplicate receipt ignored.
            agent = SimpleNamespace(model='fake', reasoning_effort='high', max_steps=100,
                                    total_input_tokens=220, total_output_tokens=50)
            result = usage_report(recorder, agent, 1)
            self.assertEqual(result['input_tokens'], 220)
            self.assertEqual(result['output_tokens'], 50)
            self.assertEqual(result['total_tokens'], 270)
            self.assertEqual(result['cached_input_tokens'], 180)
            self.assertEqual(result['reasoning_output_tokens'], 25)
            self.assertTrue(result['usage_complete'])
            self.assertTrue(result['native_counter_matches_api_receipts'])
            self.assertNotIn('not persisted', recorder.path.read_text())
            recorder.emit('llm_start', model='fake', role='test')
            incomplete = usage_report(recorder, agent, 2)
            self.assertFalse(incomplete['usage_complete'])
            self.assertIsNone(incomplete['total_tokens'])
            self.assertEqual(incomplete['known_input_tokens'], 220)


if __name__ == '__main__':
    unittest.main()
