"""Policy-guided GIS agent construction; produces instructions, never new GIS tools."""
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


LEVELS = ('General agent + shared checks', 'Compact targeted knowledge', 'Richer targeted knowledge')
FAMILIES = ('CAR', 'DPM', 'FND', 'PRG', 'SAM', 'VAI')
REASONING = ('DIA', 'PAR', 'SEL', 'VAL', 'WRK')


def _json_file(path: Path) -> dict:
    return json.loads(path.read_text(encoding='utf-8'))


class PolicyCatalog:
    """Auditable, construction-time allocation: never inspect future tasks or data."""

    def __init__(self, path: Path = HERE / 'policies.json'):
        self.path = Path(path).resolve()
        self.data = _json_file(self.path)
        self.modules: dict[str, str] = self.data['modules']
        self.categories: dict[str, dict] = self.data['categories']
        expected = {f'{family}_{reason}' for family in FAMILIES for reason in REASONING}
        if set(self.categories) != expected or len(self.modules) != 12:
            raise ValueError('Policy catalogue must contain exactly 30 categories and 12 modules.')
        for code, policy in self.categories.items():
            if policy['allocation'] not in LEVELS:
                raise ValueError(f'Invalid knowledge allocation: {code}')
            if not policy.get('construction_policy') or not policy.get('knowledge'):
                raise ValueError(f'Missing operational policy: {code}')
            if any(m not in self.modules for m in policy['modules']):
                raise ValueError(f'Unknown knowledge module in {code}')

    def plan(self, title: str, scope: str, responsibilities: list[dict]) -> dict:
        if not (3 <= len(title.strip()) <= 120 and 15 <= len(scope.strip()) <= 1000):
            raise ValueError('Provide a descriptive agent title and scope (at least 15 characters).')
        if not 1 <= len(responsibilities) <= 15:
            raise ValueError('Identify 1–15 concrete responsibilities from the requested capability.')
        seen: set[tuple[str, str]] = set()
        chosen = []
        for item in responsibilities:
            code = str(item.get('category', '')).strip().upper()
            task = str(item.get('responsibility', '')).strip()
            if code not in self.categories:
                raise ValueError(f'Unknown GIS responsibility category: {code}')
            if len(task) < 12 or len(task) > 400:
                raise ValueError('Each responsibility needs a meaningful description (12–400 chars).')
            if (code, task.lower()) in seen:
                continue
            seen.add((code, task.lower()))
            chosen.append({'category': code, 'responsibility': task, 'allocation': self.categories[code]['allocation']})
        codes = list(dict.fromkeys(item['category'] for item in chosen))
        modules = list(dict.fromkeys(m for code in codes for m in self.categories[code]['modules']
                                     if self.categories[code]['allocation'] != LEVELS[0]))
        return {
            'title': title.strip(), 'scope': scope.strip(), 'responsibilities': chosen,
            'categories': codes, 'modules': modules,
            'mode': 'skill' if modules else 'base_only',
            'allocations': {code: self.categories[code]['allocation'] for code in codes},
        }

    def guidance(self, plan: dict) -> dict:
        return {
            'mode': plan['mode'],
            'policy_details': {
                code: {
                    'allocation': self.categories[code]['allocation'],
                    'knowledge': self.categories[code]['knowledge'],
                    'construction_policy': self.categories[code]['construction_policy'],
                    'caution': self.categories[code].get('caution', ''),
                } for code in plan['categories']
            },
            'knowledge_modules': {name: self.modules[name] for name in plan['modules']},
            'note': ('A module is a reusable concept, not a fixed future-task workflow. '
                     'A category recommendation is provisional; do not guess future data problems.'),
        }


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
    _tool('plan_agent', 'Identify or refine agent responsibilities before drafting or accepting evidence; classify by GIS task-family and reasoning type. Do not predict future datasets.',
          {'title': S, 'scope': S, 'responsibilities': {'type': 'array', 'items': {
              'type': 'object', 'properties': {'category': S, 'responsibility': S},
              'required': ['category', 'responsibility'], 'additionalProperties': False}}},
          ['title', 'scope', 'responsibilities']),
    _tool('get_guidance', 'Retrieve only selected operational policies and nonredundant knowledge modules after planning.', {}, []),
    _tool('search_sources', 'Search scholarly papers (OpenAlex), GitHub, GIS Stack Exchange, or the web for targeted evidence.',
          {'provider': {'type': 'string', 'enum': ['papers', 'github', 'stackexchange', 'web']},
           'query': S, 'limit': {'type': 'integer'}, 'site': S}, ['provider', 'query']),
    _tool('read_source', 'Retrieve and parse a selected full source rather than relying on the search snippet.',
          {'source_id': S}, ['source_id']),
    _tool('inspect_source', 'Read passages within an acquired source, with line references.',
          {'source_id': S, 'query': S, 'start_line': {'type': 'integer'}, 'max_lines': {'type': 'integer'}}, ['source_id']),
    _tool('review_source', 'Accept/reject evidence with category applicability, or mark the source uncertain.',
          {'source_id': S, 'verdict': {'type': 'string', 'enum': ['accepted', 'rejected', 'uncertain']},
           'reason': S, 'category_ids': STRINGS}, ['source_id', 'verdict', 'reason', 'category_ids']),
    _tool('submit_skill', 'Write a reusable specialist skill for the selected modules. Not a dataset-specific solution.',
          {'markdown': S, 'applied_modules': STRINGS}, ['markdown', 'applied_modules']),
    _tool('review_build', 'Check knowledge allocation, skill sections, provenance, and contradictions before publication.', {}, []),
    _tool('publish_agent', 'Publish locally: SKILL.md (if warranted) and decision_record.json; no GitHub changes.',
          {'justification': S, 'limitations': STRINGS, 'allow_provisional': {'type': 'boolean'}},
          ['justification', 'limitations', 'allow_provisional']),
]


class AgentBuilder(GeneralWebAgent):
    """Reuses the Base Agent LLM/runtime and the existing evidence-research engine."""

    def __init__(self, *, output: Path, workspace: Path, overwrite: bool = False,
                 catalog: PolicyCatalog | None = None, http=None, **kwargs):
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
        self.catalog = catalog or PolicyCatalog()
        self.library = ResearchLibrary(self.runtime_for_build, http=http)
        self.plan_data: dict | None = None
        self.skill_text = ''
        self.applied_modules: list[str] = []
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
        self.plan_data = self.catalog.plan(title, scope, responsibilities)
        return {'ok': True, 'plan': self.plan_data,
                'next': 'Call get_guidance to retrieve exact policies and module descriptions.'}

    def _search(self, provider, query, limit=6, site='gis'):
        self._require_plan()
        self.research_attempts.append({'provider': provider, 'query': query})
        return self.library.search(provider, query, limit=limit, site=site)

    def _review_source(self, source_id, verdict, reason, category_ids):
        self._require_plan()
        if verdict == 'accepted' and (not category_ids or not set(category_ids) <= set(self.plan_data['categories'])):
            raise ValueError('Accepted evidence must be linked to the selected responsibility categories.')
        return self.library.review(source_id, verdict, reason, category_ids)

    def _submit_skill(self, markdown, applied_modules):
        self._require_plan()
        if self.plan_data['mode'] != 'skill':
            raise ValueError('Policies recommend the unchanged Base Agent; do not add a speculative skill.')
        if len(markdown) > 24000:
            raise ValueError('Skill is excessively long; prioritize consequential scientific decisions.')
        modules = list(dict.fromkeys(applied_modules))
        if not modules or not set(modules) <= set(self.plan_data['modules']):
            raise ValueError('Identify one or more planned modules actually expressed in the draft.')
        self.skill_text = markdown.strip() + '\n'
        self.applied_modules = modules
        draft = self.workspace / 'draft'
        draft.mkdir(exist_ok=True)
        (draft / 'SKILL.md').write_text(self.skill_text, encoding='utf-8')
        self.report = None
        return {'ok': True, 'draft': str(draft / 'SKILL.md'), 'applied_modules': modules,
                'note': 'Self-reported modules are checked for membership, not independent proof of coverage; review next.'}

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
        plan = self.plan_data
        if plan['mode'] == 'skill':
            draft = self.skill_text
            if not draft:
                errors.append('Specialized knowledge is indicated but no SKILL.md has been drafted.')
            else:
                if len(draft) < 500:
                    errors.append('Skill has insufficient substantive guidance (<500 characters).')
                if not re.search(r'^# .+', draft, re.M):
                    errors.append('Skill needs a Markdown title.')
                topics = {
                    'scope': r'(?im)^#{2,3}\s+.*(?:role|purpose|scope|capabilit)',
                    'domain knowledge': r'(?im)^#{2,3}\s+.*(?:domain|concept|principle|knowledge)',
                    'method selection': r'(?im)^#{2,3}\s+.*(?:method|decision|approach|reasoning)',
                    'assumptions': r'(?im)^#{2,3}\s+.*(?:assumption|limit|uncertaint)',
                    'validation': r'(?im)^#{2,3}\s+.*(?:validat|verif|safeguard|check)',
                }
                for topic, pattern in topics.items():
                    if not re.search(pattern, draft):
                        errors.append(f'Missing structured {topic} guidance.')
                if not self.applied_modules:
                    errors.append('No selected knowledge module recorded as applied.')
                if re.search(r'\b(?:CAR|DPM|FND|PRG|SAM|VAI)_(?:DIA|PAR|SEL|VAL|WRK)\b', draft) or re.search(r'\bC[012]\b', draft):
                    errors.append('Skill leaks builder taxonomy/experimental comparisons into the specialist instructions.')
                if len(draft) > 12000:
                    warnings.append('Long specialist skill; check for redundancy and fixed recipes.')
                if re.search(r'(?im)^(?:always|must) (?:use|apply|run) (?:e2sfca|kriging|kmeans|gwr)', draft):
                    warnings.append('Possible unconditional method prescription; prefer selection conditions.')
        elif self.skill_text:
            errors.append('The base-only recommendation must not silently gain a specialist skill.')
        try:
            accepted = self._accepted_sources()
        except (ValueError, OSError) as exc:
            errors.append(f'Research evidence integrity failure: {exc}')
            accepted = []
        if plan['mode'] == 'skill' and self.skill_text:
            linked_urls = set(re.findall(r'\]\((https?://[^)\s]+)\)', self.skill_text))
            accepted_urls = {src['url'] for src in accepted}
            unverified_urls = sorted(linked_urls - accepted_urls)
            if unverified_urls:
                errors.append('Skill includes web citations not verified in this build: ' + ', '.join(unverified_urls[:4]))
            if accepted and not (linked_urls & accepted_urls):
                warnings.append('Sources were accepted but none were cited in SKILL.md.')
        if plan['mode'] == 'skill' and any(plan['allocations'][c] == LEVELS[2] for c in plan['categories']):
            if not self.research_attempts:
                errors.append('Richer knowledge allocation requires attempting targeted research.')
            if not accepted:
                warnings.append('No accepted independently inspected source supports this richer skill; mark provisional.')
        if plan['mode'] == 'skill' and not accepted:
            warnings.append('Scientific source support not independently verified in this build.')
        self.report = {'ok': not errors, 'errors': errors, 'warnings': list(dict.fromkeys(warnings)),
                       'selected_categories': plan['categories'], 'selected_modules': plan['modules'],
                       'applied_modules': self.applied_modules, 'accepted_sources': accepted,
                       'mode': plan['mode']}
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
        if plan['mode'] == 'skill':
            self._save_atomic(skill_file, self.skill_text)
        elif skill_file.exists() and self.overwrite:
            skill_file.unlink()
        record = {
            'request': self._request, 'created_utc': datetime.now(timezone.utc).isoformat(),
            'research_workspace': str(self.workspace),
            'policy_catalog_sha256': hashlib.sha256(self.catalog.path.read_bytes()).hexdigest(),
            'skill_sha256': hashlib.sha256(self.skill_text.encode('utf-8')).hexdigest() if plan['mode'] == 'skill' else None,
            'agent_name': plan['title'], 'scope': plan['scope'], 'mode': plan['mode'],
            'base_agent': str(BASE / 'general_agent.py'), 'skill_file': 'SKILL.md' if plan['mode'] == 'skill' else None,
            'responsibilities': plan['responsibilities'], 'policy_allocations': plan['allocations'],
            'candidate_modules': plan['modules'], 'applied_modules': self.applied_modules,
            'omitted_modules': [m for m in plan['modules'] if m not in self.applied_modules],
            'reason_for_allocation': justification.strip(), 'accepted_sources': result['accepted_sources'],
            'research_attempts': self.research_attempts, 'review': result,
            'provisional': bool(result['warnings']), 'limitations': limitations,
            'policy_source': '../Policies.md', 'gis_reasoning_source': '../Spatial Problem Solving.md',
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
            'plan_agent': self._plan, 'get_guidance': lambda: self.catalog.guidance(self.plan_data),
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
    parser = argparse.ArgumentParser(description='Build a local GIS specialist by empirical knowledge allocation.')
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
