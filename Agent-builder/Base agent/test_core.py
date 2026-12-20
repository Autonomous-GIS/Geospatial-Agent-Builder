"""Offline regression tests for the base agent."""
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import general_agent as agent
from agent_runtime import AgentRuntime


class StandaloneAgentTests(unittest.TestCase):
    def test_external_skill_file_and_package(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            file = root / 'specialist.md'
            content = 'You are a hydrologist. Verify the water balance.'
            file.write_text(content)
            self.assertEqual(agent.load_skill(str(file)), (content, file.resolve()))
            package = root / 'external_package'
            package.mkdir()
            (package / 'SKILL.md').write_text(content)
            self.assertEqual(agent.load_skill(str(package))[0], content)
            old_cwd = Path.cwd()
            try:
                os.chdir(root)
                self.assertEqual(agent.load_skill('specialist.md')[1], file.resolve())
            finally:
                os.chdir(old_cwd)
            with self.assertRaises(FileNotFoundError):
                agent.load_skill(str(root / 'missing'))
        self.assertEqual(agent.load_skill(None), ('', None))

    def test_specialist_role_without_provider_access_claims(self):
        skill = 'You are a hydrologist. Verify the water balance.'
        prompt = agent.build_system_prompt(skill)
        self.assertIn('<skill>\n' + skill + '\n</skill>', prompt)
        self.assertNotIn('You are a general-purpose autonomous AI agent.', prompt)
        for prompt in [prompt, agent.build_system_prompt()]:
            self.assertIn('No authenticated data services', prompt)
            self.assertNotIn('Google Places', prompt)
            self.assertNotIn('CENSUS_API_KEY', prompt)
        self.assertFalse(hasattr(agent, 'SKILLS_DIR'))
        self.assertIsNone(agent.parse_args([]).skill)

    def test_child_environment_has_no_provider_or_broker_credentials(self):
        injected = {
            'GOOGLE_PLACES_API_KEY': 'offline-fake-place-key',
            'CENSUS_API_KEY': 'offline-fake-census-key',
            'DATA_COMMONS_KEY': 'offline-fake-dc-key',
            'OPENAI_API_KEY': 'offline-fake-parent-key',
            'KEENABLE_API_KEY_1': 'offline-fake-search-key',
            'PLACES_BROKER_DIRECTORY': '/invalid/old-broker',
            'PLACES_BROKER_TOKEN': 'offline-fake-broker-token',
            'PYTHONPATH': '/invalid/old-bootstrap',
        }
        with patch.dict(os.environ, injected):
            clean = agent._sanitized_environment()
        for name in injected:
            self.assertNotIn(name, clean)
        self.assertEqual(clean['AGENT_WORKSPACE'], str(agent.WORKSPACE))

    def test_python_execution_without_provider_modules(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            with patch.object(agent, 'WORKSPACE', workspace):
                result = agent.execute_python(
                    'from pathlib import Path\n'
                    'Path("result.txt").write_text(str(6 * 7))\n'
                    'print(6 * 7)\n'
                )
            self.assertTrue(result['ok'], result.get('stderr'))
            self.assertEqual(result['stdout'].strip(), '42')
            self.assertEqual((workspace / 'result.txt').read_text(), '42')

    def test_runtime_does_not_require_skill_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            runtime = AgentRuntime(root=root, workspace=root / 'work', data=root / 'data')
            self.assertIsNone(runtime.skills)
            self.assertFalse((root / 'Skills').exists())
            self.assertTrue(runtime.workspace.is_dir())


if __name__ == '__main__':
    unittest.main()
