"""LLM-directed GIS agent construction without empirical policy or GIScience foundation."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / 'Base agent'
if not (BASE / 'general_agent.py').is_file():
    raise RuntimeError(f'Missing unchanged Base Agent at {BASE}')
if str(BASE) not in sys.path:
    sys.path.insert(0, str(BASE))

from agent_runtime import AgentRuntime  # noqa: E402
from general_agent import GeneralWebAgent, serialize_function_call_output  # noqa: E402
from research import ResearchError, ResearchLibrary, scrub  # noqa: E402


def validate_plan(title: str, scope: str, responsibilities: list[str]) -> dict:
    """Validate only basic construction inputs; no policy taxonomy or domain modules."""
    if not (3 <= len(title.strip()) <= 120 and 15 <= len(scope.strip()) <= 1000):
        raise ValueError('Provide a descriptive agent title and scope (at least 15 characters).')
    if not isinstance(responsibilities, list) or not 1 <= len(responsibilities) <= 15:
        raise ValueError('Identify 1–15 concrete responsibilities from the requested capability.')
    seen = set()
    chosen = []
    for item in responsibilities:
        if not isinstance(item, str) or not 12 <= len(item.strip()) <= 400:
            raise ValueError('Each responsibility must be a meaningful string (12–400 chars).')
        task = item.strip()
        if task.lower() in seen:
            continue
        seen.add(task.lower())
        chosen.append({'id': f'R{len(chosen) + 1}', 'responsibility': task})
    if not chosen:
        raise ValueError('At least one unique responsibility is required.')
    return {'title': title.strip(), 'scope': scope.strip(),
            'responsibilities': chosen, 'mode': 'skill'}


def _tool(name: str, description: str, properties: dict, required: list[str]) -> dict:
    return {
        'type': 'function', 'name': name, 'description': description,
        'parameters': {'type': 'object', 'properties': properties,
                       'required': required, 'additionalProperties': False},
        'strict': False,
    }


S = {'type': 'string'}
STRINGS = {'type': 'array', 'items': S}
TOOLS = [
    _tool('plan_agent', 'Identify or revise the requested agent responsibilities using your own judgment.',
          {'title': S, 'scope': S, 'responsibilities': STRINGS},
          ['title', 'scope', 'responsibilities']),
    _tool('search_sources', 'Search scholarly papers (OpenAlex), GitHub, GIS Stack Exchange, or the web for evidence relevant to agent construction.',
          {'provider': {'type': 'string', 'enum': ['papers', 'github', 'stackexchange', 'web']},
           'query': S, 'limit': {'type': 'integer'}, 'site': S}, ['provider', 'query']),
    _tool('read_source', 'Retrieve and parse a selected full source rather than relying on the search snippet.',
          {'source_id': S}, ['source_id']),
    _tool('inspect_source', 'Read passages within an acquired source, with line references.',
          {'source_id': S, 'query': S, 'start_line': {'type': 'integer'}, 'max_lines': {'type': 'integer'}}, ['source_id']),
    _tool('review_source', 'Accept/reject evidence and link accepted sources to planned responsibilities.',
          {'source_id': S, 'verdict': {'type': 'string', 'enum': ['accepted', 'rejected', 'uncertain']},
           'reason': S, 'category_ids': STRINGS}, ['source_id', 'verdict', 'reason', 'category_ids']),
    _tool('submit_skill', 'Draft a reusable specialist skill using your own assessment of useful knowledge.',
          {'markdown': S}, ['markdown']),
    _tool('review_build', 'Check output structure and evidence provenance before publication.', {}, []),
    _tool('publish_agent', 'Publish SKILL.md and decision_record.json locally, without GitHub changes.',
          {'justification': S, 'limitations': STRINGS, 'allow_provisional': {'type': 'boolean'}},
          ['justification', 'limitations', 'allow_provisional']),
]


class AgentBuilder(GeneralWebAgent):
    """Reuses the Base Agent LLM/runtime and the existing evidence-research engine."""

    def __init__(self, *, output: Path, workspace: Path, overwrite: bool = False,
                 http=None, **kwargs):
        self.output = Path(output).expanduser().resolve()
        research_root = Path(workspace).expanduser().resolve()
        if self.output == research_root or self.output in research_root.parents or research_root in self.output.parents:
            raise ValueError('Separate output and research workspace to keep releases clean.')
        if self.output.exists() and any(self.output.iterdir()) and not overwrite:
            raise FileExistsError(f'Output is not empty: {self.output}; use --overwrite explicitly.')
        # Each construction has isolated evidence, even when a workspace root is reused.
        self.workspace = research_root / ('run_' + uuid.uuid4().hex[:16])
        self.workspace.mkdir(parents=True, exist_ok=False)
        self.runtime_for_build = AgentRuntime(root=self.workspace, workspace=self.workspace / 'workspace',
                                              data=self.workspace / 'data')
        self.library = ResearchLibrary(self.runtime_for_build, http=http)
        self.plan_data: dict | None = None
        self.skill_text = ''
        self.research_attempts: list[dict] = []
        self.report: dict | None = None
        self.published = False
        self.overwrite = overwrite
        kwargs.pop('skill_markdown', None)
        kwargs.pop('experience_enabled', None)
        kwargs.pop('runtime', None)
        super().__init__(runtime=self.runtime_for_build, skill_markdown='', experience_enabled=False,
                         max_steps=kwargs.pop('max_steps', 100), **kwargs)
        self.system_prompt = (HERE / 'INSTRUCTIONS.md').read_text(encoding='utf-8')
        self.turn_system_prompt = self.system_prompt
        # Suppress intermediate streaming text until publish_agent succeeds.
        self.skill_markdown = 'Agent Builder orchestration (not a specialist skill)'

    def _run_model(self):
        return self.client.responses.create(
            model=self.model, instructions=self.turn_system_prompt,
            input=self._model_input_items(), reasoning={'effort': self.reasoning_effort},
            tools=TOOLS, tool_choice='auto', parallel_tool_calls=False, stream=True,
        )

    def _require_plan(self):
        if not self.plan_data:
            raise ValueError('Call plan_agent before research or drafting.')

    def _plan(self, title, scope, responsibilities):
        if self.skill_text or any((src.get('review') or {}).get('verdict') == 'accepted'
                                  for src in self.library.sources.values()):
            raise ValueError('Cannot change responsibilities after drafting or accepting evidence.')
        self.plan_data = validate_plan(title, scope, responsibilities)
        return {'ok': True, 'plan': self.plan_data,
                'next': 'Research as needed, draft a specialist skill, review, and publish.'}

    def _search(self, provider, query, limit=6, site='gis'):
        self._require_plan()
        self.research_attempts.append({'provider': provider, 'query': query})
        return self.library.search(provider, query, limit=limit, site=site)

    def _review_source(self, source_id, verdict, reason, category_ids):
        self._require_plan()
        ids = {item['id'] for item in self.plan_data['responsibilities']}
        if verdict == 'accepted' and (not category_ids or not set(category_ids) <= ids):
            raise ValueError('Accepted evidence must reference planned responsibility IDs (R1, R2, ...).')
        return self.library.review(source_id, verdict, reason, category_ids)

    def _submit_skill(self, markdown):
        self._require_plan()
        if not isinstance(markdown, str) or not 100 <= len(markdown) <= 24000:
            raise ValueError('Provide a specialist skill of 100–24000 characters.')
        self.skill_text = markdown.strip() + '\n'
        draft = self.workspace / 'draft'
        draft.mkdir(exist_ok=True)
        (draft / 'SKILL.md').write_text(self.skill_text, encoding='utf-8')
        self.report = None
        return {'ok': True, 'draft': str(draft / 'SKILL.md'),
                'note': 'Skill draft saved; review before publication.'}

    def _accepted_sources(self) -> list[dict]:
        sources = []
        for source in self.library.sources.values():
            review = source.get('review') or {}
            if review.get('verdict') == 'accepted':
                self.library.verify(source)
                sources.append({'id': source['id'], 'title': source['title'], 'url': source['url'],
                                'provider': source['provider'], 'categories': review['decision_ids'],
                                'reason': review['reason'], 'sha256': source.get('text_sha256')})
        return sources

    def _review_build(self) -> dict:
        self._require_plan()
        errors, warnings = [], []
        draft = self.skill_text
        if not draft:
            errors.append('No SKILL.md draft has been submitted.')
        else:
            if not re.search(r'^# .+', draft, re.M):
                errors.append('Skill needs a Markdown title.')
            if len(draft) > 12000:
                warnings.append('Long skill; check readability and redundancy.')
        try:
            accepted = self._accepted_sources()
        except (ValueError, OSError) as exc:
            errors.append(f'Research evidence integrity failure: {exc}')
            accepted = []
        if draft:
            linked_urls = set(re.findall(r'\]\((https?://[^)\s]+)\)', draft))
            accepted_urls = {src['url'] for src in accepted}
            unverified_urls = sorted(linked_urls - accepted_urls)
            if unverified_urls:
                errors.append('Skill includes web citations not verified in this build: ' +
                              ', '.join(unverified_urls[:4]))
            if accepted and not linked_urls.intersection(accepted_urls):
                warnings.append('Sources were accepted but none were cited in SKILL.md.')
        if not accepted:
            warnings.append('No independently inspected research sources were accepted in this build.')
        self.report = {'ok': not errors, 'errors': errors, 'warnings': list(dict.fromkeys(warnings)),
                       'responsibilities': self.plan_data['responsibilities'],
                       'accepted_sources': accepted, 'mode': 'skill'}
        return self.report

    @staticmethod
    def _save_atomic(path: Path, content: str):
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile('w', encoding='utf-8', dir=path.parent,
                                         delete=False, prefix='.draft-') as fp:
            tmp = Path(fp.name)
            fp.write(content)
        try:
            tmp.replace(path)
        finally:
            if tmp.exists():
                tmp.unlink()

    def _publish(self, justification, limitations, allow_provisional):
        result = self._review_build()
        if result['errors']:
            return {'ok': False, 'published': False, 'errors': result['errors'], 'warnings': result['warnings']}
        if len(justification.strip()) < 30:
            raise ValueError('Explain the construction-time allocation in at least 30 characters.')
        if result['warnings'] and (not allow_provisional or not limitations):
            return {'ok': False, 'published': False, 'errors': [], 'warnings': result['warnings'],
                    'note': 'Review warnings, or explicitly publish provisionally with limitations.'}
        plan = self.plan_data
        self.output.mkdir(parents=True, exist_ok=True)
        skill_file = self.output / 'SKILL.md'
        self._save_atomic(skill_file, self.skill_text)
        record = {
            'request': self._request, 'created_utc': datetime.now(timezone.utc).isoformat(),
            'research_workspace': str(self.workspace),
            'baseline': 'LLM-directed; no empirical policy lookup or supplied GIScience foundation',
            'skill_sha256': hashlib.sha256(self.skill_text.encode('utf-8')).hexdigest(),
            'agent_name': plan['title'], 'scope': plan['scope'], 'mode': 'skill',
            'base_agent': str(BASE / 'general_agent.py'), 'skill_file': 'SKILL.md',
            'responsibilities': plan['responsibilities'],
            'reason_for_knowledge_selection': justification.strip(),
            'accepted_sources': result['accepted_sources'],
            'research_attempts': self.research_attempts, 'review': result,
            'provisional': bool(result['warnings']), 'limitations': limitations,
            'note': 'Construction review does not demonstrate effectiveness on unseen GIS tasks.',
        }
        self._save_atomic(self.output / 'decision_record.json', json.dumps(record, ensure_ascii=False, indent=2) + '\n')
        self.published = True
        return {'ok': True, 'published': True, 'mode': plan['mode'],
                'output': str(self.output), 'skill_file': str(skill_file) if plan['mode'] == 'skill' else None,
                'decision_record': str(self.output / 'decision_record.json'),
                'warnings': result['warnings']}

    def _dispatch(self, name: str, arguments: dict):
        handlers = {
            'plan_agent': self._plan,
            'search_sources': self._search, 'read_source': self.library.read,
            'inspect_source': self.library.inspect, 'review_source': self._review_source,
            'submit_skill': self._submit_skill, 'review_build': self._review_build,
            'publish_agent': self._publish,
        }
        if name not in handlers:
            raise ValueError('Unknown builder operation.')
        if name != 'plan_agent':
            self._require_plan()
        return handlers[name](**arguments)

    def ask(self, request: str) -> dict:
        """One construction job, completed synchronously; no GitHub push or tool creation."""
        if not request.strip() or self.plan_data:
            raise ValueError('Provide one new GIS agent request per AgentBuilder instance.')
        self._request = request.strip()
        self.turn_system_prompt = self.system_prompt
        self.input_items = [{'role': 'user', 'content': request.strip()}]
        for step in range(1, self.max_steps + 1):
            response = self._run_model_with_timeout_retries()
            self.input_items.extend(response.output)
            calls = [item for item in response.output if getattr(item, 'type', None) == 'function_call']
            if calls:
                for call in calls:
                    try:
                        arguments = json.loads(call.arguments)
                        result = self._dispatch(call.name, arguments)
                    except (ValueError, TypeError, KeyError, ResearchError, OSError) as exc:
                        result = {'ok': False, 'error': scrub(f'{type(exc).__name__}: {exc}')}
                    self.input_items.append({'type': 'function_call_output', 'call_id': call.call_id,
                                             'output': serialize_function_call_output(result)})
                if self.published:
                    return {'ok': True, 'output': str(self.output), 'mode': self.plan_data['mode'],
                            'decision_record': str(self.output / 'decision_record.json')}
                continue
            self.input_items.append({'role': 'user', 'content':
                                     'The requested agent has not yet been published. Continue with the documented '
                                     'builder tools: plan, research as needed, draft, review, and publish. '
                                     'Do not claim completion without publish_agent.'})
        return {'ok': False, 'error': f'Build reached the step limit ({self.max_steps}); '
                                        'draft/research may remain in the local workspace.',
                'workspace': str(self.workspace)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description='Build a GIS specialist using LLM judgment without empirical policy guidance.')
    parser.add_argument('request', help='The kind of GIS agent to build (not a future dataset/task).')
    parser.add_argument('--output', required=True, type=Path, help='Local output folder for SKILL.md and decision_record.json.')
    parser.add_argument('--workspace', type=Path, default=None, help='Separate local research/work folder.')
    parser.add_argument('--overwrite', action='store_true', help='Allow an existing non-empty output folder.')
    parser.add_argument('--max-steps', type=int, default=100)
    args = parser.parse_args(argv)
    if not 3 <= args.max_steps <= 100:
        parser.error('--max-steps must be between 3 and 100.')
    workspace = args.workspace or args.output.parent / ('.agent-builder-work-' + args.output.name)
    builder = AgentBuilder(output=args.output, workspace=workspace, overwrite=args.overwrite,
                           max_steps=args.max_steps, show_tool_activity=False, show_web_activity=False)
    result = builder.ask(args.request)
    print(json.dumps(result, indent=2))
    return 0 if result['ok'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
