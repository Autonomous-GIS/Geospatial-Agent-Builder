"""Offline no-policy baseline regression tests; no API or network calls."""
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from builder import AgentBuilder, TOOLS, validate_plan, HERE


class FakeLibrary:
    def __init__(self):
        self.sources = {}

    def verify(self, source):
        return None

    def read(self, *args, **kwargs):
        return {'ok': True}

    def inspect(self, *args, **kwargs):
        return {'ok': True}

    def search(self, *args, **kwargs):
        return {'ok': True, 'results': []}

    def review(self, *args, **kwargs):
        return {'ok': True}


SKILL = '''# Spatial Access Agent

This agent supports evaluation of spatial accessibility to public services.
It can analyze supplied geographic data, choose useful quantitative methods,
implement computations with the Base Agent, explain results, and summarize
important assumptions. It does not claim that the same method fits every
future request. The agent should describe any evidence it did not verify.
'''


def make_builder(root, steps=None):
    b = AgentBuilder.__new__(AgentBuilder)
    b.library = FakeLibrary()
    b.plan_data = None
    b.skill_text = ''
    b.research_attempts = []
    b.report = None
    b.output = root / 'output'
    b.workspace = root / 'research'
    b.workspace.mkdir(exist_ok=True)
    b.overwrite = False
    b.published = False
    b.max_steps = 12
    b.system_prompt = (HERE / 'INSTRUCTIONS.md').read_text()
    b.input_items = []
    if steps is not None:
        responses = []
        for i, (name, args) in enumerate(steps):
            call = SimpleNamespace(type='function_call', name=name,
                                   arguments=json.dumps(args), call_id=f'call_{i}')
            responses.append(SimpleNamespace(output=[call]))
        b._run_model_with_timeout_retries = lambda: responses.pop(0)
    return b


class BaselineTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_plan_uses_descriptions_not_taxonomy(self):
        plan = validate_plan('Spatial Agent',
            'Analyze geographic accessibility using available data',
            ['Compare suitable service access measurements',
             'Explain assumptions for geographic estimates'])
        self.assertEqual(len(plan['responsibilities']), 2)
        self.assertEqual(plan['responsibilities'][0]['id'], 'R1')
        self.assertNotIn('allocation', json.dumps(plan).lower())
        self.assertNotIn('modules', plan)
        self.assertNotIn('categories', plan)

    def test_reject_invalid_plan(self):
        with self.assertRaises(ValueError):
            validate_plan('X', 'Short', ['Choose spatial methods'])
        with self.assertRaises(ValueError):
            validate_plan('Good title', 'Long enough descriptive scope', ['tiny'])

    def test_no_policy_or_guidance_tool(self):
        names = {x['name'] for x in TOOLS}
        self.assertEqual(names, {'plan_agent','search_sources','read_source',
                         'inspect_source','review_source','submit_skill',
                         'review_build','publish_agent'})
        self.assertFalse((HERE / 'policies.json').exists())
        prompt = (HERE / 'INSTRUCTIONS.md').read_text()
        self.assertNotIn('30 empirical', prompt)
        self.assertNotIn('GIScience reasoning foundation', prompt)

    def test_source_review_requires_responsibility(self):
        b = make_builder(self.root)
        b._plan('Access Agent', 'Research access to health services',
                ['Evaluate proximity and access to services'])
        with self.assertRaisesRegex(ValueError, 'responsibility IDs'):
            b._review_source('id1', 'accepted', 'This source is relevant to access analysis', ['SAM_SEL'])
        self.assertTrue(b._review_source('id1', 'accepted',
                'This source supports service access measures', ['R1'])['ok'])

    def test_submit_and_publish_provisional(self):
        b = make_builder(self.root)
        b._request = 'Build an accessibility specialist'
        b._plan('Access Agent', 'Analyze access to services with GIS',
                ['Evaluate geographic access to public facilities'])
        b._submit_skill(SKILL)
        report = b._review_build()
        self.assertTrue(report['ok'], report)
        self.assertTrue(report['warnings'])
        blocked = b._publish('LLM chose general skill knowledge for these responsibilities.', [], False)
        self.assertFalse(blocked['published'])
        result = b._publish('LLM independently selected relevant skill knowledge.',
                            ['No independently inspected sources in offline test'], True)
        self.assertTrue(result['published'])
        record = json.loads((b.output / 'decision_record.json').read_text())
        self.assertEqual(record['baseline'].split(';')[0], 'LLM-directed')
        self.assertNotIn('policy_allocations', record)
        self.assertNotIn('candidate_modules', record)
        self.assertTrue((b.output / 'SKILL.md').is_file())

    def test_unverified_citation_rejected(self):
        b = make_builder(self.root)
        b._plan('Access Agent', 'Evaluate service access with GIS',
                ['Select relevant access indicators for service locations'])
        b._submit_skill(SKILL + '\n[Unreviewed](https://example.com/unverified)\n')
        result = b._review_build()
        self.assertFalse(result['ok'])
        self.assertTrue(any('not verified' in e for e in result['errors']))

    def test_no_policy_in_output_or_research(self):
        b = make_builder(self.root)
        b._request = 'Build an accessibility specialist'
        b._plan('Access Agent', 'Evaluate service access with GIS',
                ['Select relevant access indicators for service locations'])
        b._submit_skill(SKILL)
        b._publish('Independent LLM skill choice for planned capabilities.',
                   ['Offline test lacks independent sources'], True)
        record = (b.output / 'decision_record.json').read_text()
        self.assertNotIn('policy_catalog_sha256', record)
        self.assertNotIn('policy_source', record)
        self.assertNotIn('gis_reasoning_source', record)

    def test_end_to_end_tool_loop(self):
        steps = [
            ('plan_agent', {'title': 'Spatial Access Agent',
                'scope': 'Evaluate geographic accessibility to public services',
                'responsibilities': ['Choose useful spatial access measures']}),
            ('search_sources', {'provider': 'papers', 'query': 'spatial access'}),
            ('submit_skill', {'markdown': SKILL}),
            ('review_build', {}),
            ('publish_agent', {'justification': 'Independent LLM-directed assessment of the requested capabilities.',
                'limitations': ['Offline test lacks accepted full-text sources'],
                'allow_provisional': True}),
        ]
        b = make_builder(self.root, steps)
        result = b.ask('Build an accessibility agent')
        self.assertTrue(result['ok'], result)
        self.assertEqual(sorted(x.name for x in b.output.iterdir()), ['SKILL.md', 'decision_record.json'])


if __name__ == '__main__':
    unittest.main()
