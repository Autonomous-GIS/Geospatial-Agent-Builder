"""Offline regression tests: no model, external requests, or GitHub mutations."""
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from builder import FAMILIES, REASONING, LEVELS, PolicyCatalog, AgentBuilder


class FakeLibrary:
    sources = {}

    @staticmethod
    def verify(source):
        return None

    @staticmethod
    def read(*args, **kwargs):
        return {'ok': True}

    @staticmethod
    def inspect(*args, **kwargs):
        return {'ok': True}

    @staticmethod
    def search(*args, **kwargs):
        return {'ok': True, 'results': []}

    @staticmethod
    def review(*args, **kwargs):
        return {'ok': True}


def catalog_fixture(path):
    modules = {f'module-{n}': f'GIS guidance for module {n}' for n in range(12)}
    cats = {}
    for family in FAMILIES:
        for reason in REASONING:
            code = f'{family}_{reason}'
            cats[code] = {
                'allocation': LEVELS[0] if code in {'DPM_VAL', 'FND_WRK', 'PRG_PAR', 'PRG_SEL'} else LEVELS[2] if code == 'SAM_SEL' else LEVELS[1],
                'modules': ['module-1', 'module-2'], 'knowledge': 'Relevant geographic concepts',
                'construction_policy': 'Prepare flexible method knowledge without guessing future data.',
                'general_sufficiency': 'Normal coding is base agent capability.',
                'caution': 'Do not force an algorithm.'
            }
    path.write_text(json.dumps({'modules': modules, 'categories': cats}), encoding='utf8')
    return PolicyCatalog(path)


SKILL = '''# Accessibility Specialist

## Role and scope
Help evaluate spatial access to public services; explain when access can and cannot be inferred.

## Domain knowledge
Catchment areas represent competing supply and demand; administrative boundaries may obscure service reach.

## Method selection and reasoning
Compare network travel-time accessibility with straight-line proximity and 2SFCA family methods. Choose using observed mobility constraints, population support, supply units, and intended interpretation, not a preset radius.

## Assumptions and limitations
The availability of travel networks, facility capacity, and population counts must be checked. Missing capacity must not be treated as zero capacity without evidence.

## Validation and safeguards
Verify denominators, eligible facility classes, travel-time interpretation, boundary effects and sensitivity before reporting results. Explain uncertainty and avoid causal claims without design.
'''


def builder_fixture(tmp, policy, responsibilities):
    obj = AgentBuilder.__new__(AgentBuilder)
    obj.output = tmp / 'output'
    obj.workspace = tmp / 'work'
    obj.workspace.mkdir()
    obj.catalog = policy
    obj.plan_data = policy.plan('Access Research Agent', 'Prepare reusable geographic measurement and validation capacity', responsibilities)
    obj.library = FakeLibrary()
    obj.skill_text = ''
    obj.applied_modules = []
    obj.research_attempts = []
    obj.report = None
    obj.published = False
    obj.overwrite = False
    obj._request = 'Build a GIS accessibility agent.'
    return obj


class PolicyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.catalog = catalog_fixture(self.root / 'policies.json')

    def tearDown(self):
        self.tmp.cleanup()

    def test_validates_matrix(self):
        self.assertEqual(len(self.catalog.categories), 30)
        self.assertEqual(len(self.catalog.modules), 12)

    def test_only_construction_time_responsibilities(self):
        plan = self.catalog.plan('Healthcare Agent', 'Evaluate accessibility to healthcare services in GIS', [
            {'category': 'SAM_SEL', 'responsibility': 'Select methods of measuring population access to services'},
            {'category': 'FND_SEL', 'responsibility': 'Choose appropriate geographic distance representations'},
        ])
        self.assertEqual(plan['mode'], 'skill')
        self.assertEqual(plan['modules'], ['module-1', 'module-2'])
        self.assertEqual(plan['allocations']['SAM_SEL'], LEVELS[2])
        guidance = self.catalog.guidance(plan)
        self.assertEqual(len(guidance['knowledge_modules']), 2)
        self.assertNotIn('input_dataset', str(guidance))

    def test_base_only_allocation(self):
        plan = self.catalog.plan('GIS Programming Agent', 'Provide ordinary spatial programming and reproducibility checks', [
            {'category': 'PRG_SEL', 'responsibility': 'Choose ordinary programming patterns for geospatial tasks'},
        ])
        self.assertEqual(plan['mode'], 'base_only')
        self.assertEqual(plan['modules'], [])

    def test_unknown_category_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Unknown'):
            self.catalog.plan('GIS Analysis Agent', 'Perform reusable spatial research and analyses', [
                {'category': 'SAM_FAKE', 'responsibility': 'Make a spatial model for geographic problems'}])

    def test_base_only_does_not_make_placeholder_skill(self):
        b = builder_fixture(self.root, self.catalog, [
            {'category': 'PRG_SEL', 'responsibility': 'Select code constructs for geospatial programming'}])
        self.assertTrue(b._review_build()['ok'])
        publish = b._publish('General-purpose programming was sufficient, and no additional GIS theory is supported.', [], False)
        self.assertTrue(publish['ok'])
        self.assertFalse((b.output / 'SKILL.md').exists())
        record = json.loads((b.output / 'decision_record.json').read_text())
        self.assertEqual(record['mode'], 'base_only')
        self.assertIsNone(record['skill_file'])

    def test_richer_requires_research_attempt_and_provisional_release(self):
        b = builder_fixture(self.root, self.catalog, [
            {'category': 'SAM_SEL', 'responsibility': 'Compare methods for measurement of spatial service access'}])
        b._submit_skill(SKILL, ['module-1'])
        report = b._review_build()
        self.assertFalse(report['ok'])
        self.assertTrue(any('research' in e.lower() for e in report['errors']))
        b.research_attempts.append({'provider': 'papers', 'query': 'access methods'})
        report = b._review_build()
        self.assertTrue(report['ok'], report)
        self.assertTrue(report['warnings'])
        blocked = b._publish('Research-based spatial decisions warrant additional domain knowledge and validation.', [], False)
        self.assertFalse(blocked['published'])
        result = b._publish('Research-based spatial decisions warrant additional domain knowledge and validation.', ['Source inspection was unavailable in this test.'], True)
        self.assertTrue(result['published'])
        self.assertTrue((b.output / 'SKILL.md').exists())
        record = json.loads((b.output / 'decision_record.json').read_text())
        self.assertEqual(record['applied_modules'], ['module-1'])
        self.assertTrue(record['provisional'])

    def test_unplanned_module_rejected(self):
        b = builder_fixture(self.root, self.catalog, [
            {'category': 'SAM_SEL', 'responsibility': 'Select spatial service access methodologies'}])
        with self.assertRaisesRegex(ValueError, 'planned modules'):
            b._submit_skill(SKILL, ['unlisted'])

    def test_untested_sketch_not_claimed_validated(self):
        b = builder_fixture(self.root, self.catalog, [
            {'category': 'SAM_SEL', 'responsibility': 'Select spatial service access methodologies'}])
        b._submit_skill('# Skill\n\nUse all methods without checking anything.', ['module-1'])
        result = b._review_build()
        self.assertFalse(result['ok'])
        self.assertTrue(any('Missing structured' in e for e in result['errors']))

    def test_plan_can_be_revised_before_drafting(self):
        b = builder_fixture(self.root, self.catalog, [
            {'category': 'PRG_SEL', 'responsibility': 'Select general-purpose spatial programming methods'}])
        result = b._plan('Access Research Agent',
                         'Prepare geographic measurement and validation expertise for access analysis',
                         [{'category': 'SAM_SEL', 'responsibility': 'Choose service accessibility methods and assumptions'}])
        self.assertEqual(result['plan']['mode'], 'skill')
        b._submit_skill(SKILL, ['module-1'])
        with self.assertRaisesRegex(ValueError, 'Cannot change'):
            b._plan('Access Research Agent', 'A changed and incompatible capability request',
                    [{'category': 'PRG_SEL', 'responsibility': 'Choose ordinary programming methods'}])

    def test_unverified_source_link_is_rejected(self):
        b = builder_fixture(self.root, self.catalog, [
            {'category': 'SAM_SEL', 'responsibility': 'Select spatial service access methodologies'}])
        b._submit_skill(SKILL + '\n## References\n\n[Not inspected](https://example.com/fake-paper)\n', ['module-1'])
        b.research_attempts.append({'provider': 'papers', 'query': 'access'})
        report = b._review_build()
        self.assertFalse(report['ok'])
        self.assertTrue(any('not verified' in e for e in report['errors']))


    def test_builder_metadata_does_not_leak_to_specialist(self):
        b = builder_fixture(self.root, self.catalog, [
            {'category': 'SAM_SEL', 'responsibility': 'Select scientific spatial accessibility methods'}])
        b._submit_skill(SKILL + '\n\nSAM_SEL was better than C0 in the experiments.\n', ['module-1'])
        b.research_attempts.append({'provider': 'papers', 'query': 'access methods'})
        report = b._review_build()
        self.assertFalse(report['ok'])
        self.assertTrue(any('taxonomy' in e for e in report['errors']))


    def _loop_builder(self, steps):
        b = AgentBuilder.__new__(AgentBuilder)
        b.catalog = self.catalog
        b.library = FakeLibrary()
        b.plan_data = None
        b.skill_text = ''
        b.applied_modules = []
        b.research_attempts = []
        b.report = None
        b.output = self.root / 'out'
        b.workspace = self.root / 'research'
        b.workspace.mkdir(exist_ok=True)
        b.overwrite = False
        b.published = False
        b.max_steps = 12
        b.system_prompt = 'Tool orchestration test'
        b.input_items = []
        responses = []
        for i, (name, arguments) in enumerate(steps):
            call = SimpleNamespace(type='function_call', name=name,
                                   arguments=json.dumps(arguments), call_id=f'call_{i}')
            responses.append(SimpleNamespace(output=[call]))
        b._run_model_with_timeout_retries = lambda: responses.pop(0)
        return b

    def test_end_to_end_base_only_tool_loop(self):
        steps = [
            ('plan_agent', {'title': 'Programming Agent',
                            'scope': 'Provide ordinary GIS programming and verification services',
                            'responsibilities': [{'category': 'PRG_SEL',
                                                  'responsibility': 'Choose routine spatial code operations'}]}),
            ('get_guidance', {}), ('review_build', {}),
            ('publish_agent', {'justification': 'A base agent with ordinary safeguards is sufficient for these programming responsibilities.',
                               'limitations': [], 'allow_provisional': False}),
        ]
        b = self._loop_builder(steps)
        result = b.ask('Build a GIS programming agent')
        self.assertTrue(result['ok'])
        self.assertEqual(result['mode'], 'base_only')
        self.assertEqual(sorted(x.name for x in b.output.iterdir()), ['decision_record.json'])

    def test_end_to_end_specialist_tool_loop(self):
        steps = [
            ('plan_agent', {'title': 'Spatial Accessibility Agent',
                            'scope': 'Build reusable scientific expertise for measuring geographic access to health services',
                            'responsibilities': [{'category': 'SAM_SEL',
                                                  'responsibility': 'Choose scientifically meaningful accessibility models'}]}),
            ('get_guidance', {}),
            ('search_sources', {'provider': 'papers', 'query': 'healthcare spatial accessibility modeling'}),
            ('submit_skill', {'markdown': SKILL, 'applied_modules': ['module-1']}),
            ('review_build', {}),
            ('publish_agent', {'justification': 'Geographic construct and method decisions require supplemental access-model reasoning.',
                               'limitations': ['Research was unavailable in the offline test.'],
                               'allow_provisional': True}),
        ]
        b = self._loop_builder(steps)
        result = b.ask('Build a spatial access agent')
        self.assertTrue(result['ok'])
        self.assertEqual(result['mode'], 'skill')
        self.assertEqual(sorted(x.name for x in b.output.iterdir()), ['SKILL.md', 'decision_record.json'])
        record = json.loads((b.output / 'decision_record.json').read_text())
        self.assertEqual(record['applied_modules'], ['module-1'])
        self.assertTrue(record['provisional'])



if __name__ == '__main__':
    unittest.main()