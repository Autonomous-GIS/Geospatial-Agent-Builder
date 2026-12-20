#!/usr/bin/env python3
"""Build one Cartography specialist and measure API usage, then smoke-test it.

Uses the existing builder and Base Agent. No benchmark questions/data are read.
Generated release, research, synthetic inputs, outputs and receipts stay local.
"""
from __future__ import annotations

from datetime import datetime, timezone
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import sys
import time
import uuid

from dotenv import load_dotenv

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
load_dotenv(REPO / '.env', override=False)

from builder import AgentBuilder
from agent_runtime import AgentRuntime, Recorder, instrument_client
from general_agent import GeneralWebAgent


def save(path, value):
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')
    temporary.replace(path)


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class UsageRecorder(Recorder):
    """Retain API usage and tool metadata, without prompts or private reasoning."""
    def __init__(self, path, phase):
        super().__init__(path)
        self.phase = phase

    def emit(self, kind, **data):
        if kind == 'llm_start':
            data = {k: v for k, v in data.items() if k in {'role', 'model'}}
        elif kind == 'llm_response':
            data = {k: v for k, v in data.items() if k != 'output'}
        super().emit(kind, **data)
        if kind == 'llm_response':
            usage = data.get('usage') or {}
            print(json.dumps({'phase': self.phase, 'call_completed': len(self.seen),
                              'input_tokens': usage.get('input_tokens'),
                              'output_tokens': usage.get('output_tokens') or 0}), flush=True)


def usage_report(recorder, agent, elapsed):
    result = recorder.metrics(elapsed)
    receipts = [e for e in recorder.events if e['kind'] == 'llm_response']
    known = [e['usage'] for e in receipts if e.get('usage') is not None]
    result['cached_input_tokens'] = sum((u.get('input_tokens_details') or {}).get('cached_tokens', 0) or 0 for u in known)
    result['reasoning_output_tokens'] = sum((u.get('output_tokens_details') or {}).get('reasoning_tokens', 0) or 0 for u in known)
    result['api_response_ids'] = [e.get('response_id') for e in receipts]
    result['builder_tool_calls'] = sum(e['kind'] == 'builder_tool' for e in recorder.events)
    result['model'] = agent.model
    result['reasoning_effort'] = agent.reasoning_effort
    result['maximum_steps'] = agent.max_steps
    result['agent_counter_input_tokens'] = agent.total_input_tokens
    result['agent_counter_output_tokens'] = agent.total_output_tokens
    result['native_counter_matches_api_receipts'] = (
        agent.total_input_tokens == result['known_input_tokens'] and
        agent.total_output_tokens == result['known_output_tokens'])
    result['accounting_note'] = ('API-reported usage summed over requests, including repeated conversation context. '
                                 'Cached tokens are part of input tokens; reasoning tokens are part of output tokens. '
                                 'Do not add either breakdown again. Unreported usage is not estimated.')
    return result


def synthetic_inputs(path):
    # A deterministic fixture created only after the specialist release is frozen.
    rows = [('A', 100, 30), ('B', 200, 160), ('C', 100, 0),
            ('D', 0, 0), ('E', 100, None), ('F', 50, 25)]
    features = []
    for i, (area, total, connected) in enumerate(rows):
        x, y = (i % 3) * 1000, (i // 3) * 1000
        ring = [[x, y], [x + 1000, y], [x + 1000, y + 1000], [x, y + 1000], [x, y]]
        features.append({'type': 'Feature', 'properties': {
            'area_id': area, 'eligible_households': total, 'connected_households': connected},
            'geometry': {'type': 'Polygon', 'coordinates': [ring]}})
    save(path / 'areas.geojson', {'type': 'FeatureCollection',
         'crs': {'type': 'name', 'properties': {'name': 'EPSG:3857'}}, 'features': features})
    (path / 'README.txt').write_text('Six fictional zones on a schematic metric grid, not real locations. '
                                    'Household counts are synthetic. Missing observations are null; '
                                    'a zero denominator does not define a percentage.\n')


def check_smoke(workspace):
    expected = {'A': 30.0, 'B': 80.0, 'C': 0.0, 'D': None, 'E': None, 'F': 50.0}
    with (workspace / 'coverage.csv').open(newline='') as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == 6 and {r['area_id'] for r in rows} == set(expected), 'Incorrect zone coverage'
    for row in rows:
        value = row['coverage_pct'].strip()
        actual = None if value.lower() in {'', 'nan', 'null', 'none', 'na', 'n/a'} else float(value.rstrip('%'))
        target = expected[row['area_id']]
        assert (actual is None if target is None else actual is not None and math.isclose(actual, target, abs_tol=1e-6)), row
    from PIL import Image
    with Image.open(workspace / 'coverage_map.png') as image:
        assert min(image.size) >= 300, 'Map too small to inspect'
        assert len(image.convert('RGB').getcolors(maxcolors=256) or []) != 1, 'Blank map'
        dimensions = list(image.size)
    assert len((workspace / 'brief.md').read_text().strip()) >= 100, 'Missing substantive brief'
    return {'passed': True, 'zones_checked': 6, 'percentages_match_independent_fixture': True,
            'zero_preserved': True, 'missing_and_zero_denominator_remain_undefined': True,
            'map_dimensions': dimensions, 'brief_present': True,
            'scope': 'Synthetic smoke test, not evaluation on held-out benchmark questions.'}


def main():
    if not os.environ.get('OPENAI_API_KEY'):
        raise SystemExit('OPENAI_API_KEY is missing')
    run_id = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '_' + uuid.uuid4().hex[:8]
    root = REPO / 'Agent-builder/Benchmark/Temp/data/agent_build_pilots' / run_id
    root.mkdir(parents=True, exist_ok=False)
    print('Pilot directory:', root, flush=True)
    request = 'Build a GIS agent specializing in Cartography.'
    save(root / 'configuration.json', {'request': request, 'python_executable': sys.executable,
         'conda_prefix': sys.prefix, 'maximum_build_steps': 100, 'maximum_smoke_steps': 100,
         'benchmark_material_supplied_to_builder': False,
         'source_sha256': {str(p.relative_to(REPO)): digest(p) for p in [
             HERE / 'builder.py', HERE / 'policies.json', HERE / 'research.py', HERE / 'INSTRUCTIONS.md',
             HERE.parent / 'Base agent/general_agent.py', HERE.parent / 'Base agent/agent_runtime.py']}})
    save(root / 'status.json', {'phase': 'building', 'request': request})
    (root / 'request.txt').write_text(request + '\n')
    build_recorder = UsageRecorder(root / 'builder_events.jsonl', 'builder')
    builder = AgentBuilder(output=root / 'release', workspace=root / 'research', max_steps=100,
                           accounting_role='builder', show_tool_activity=False,
                           show_web_activity=False, show_memory_activity=False)
    builder.runtime_for_build.recorder = build_recorder
    instrument_client(builder.client, build_recorder, 'builder')
    dispatch = builder._dispatch

    def record_dispatch(name, arguments):
        started = time.monotonic()
        try:
            result = dispatch(name, arguments)
        except Exception as exc:
            build_recorder.emit('builder_tool', name=name, ok=False,
                                error=type(exc).__name__, seconds=time.monotonic() - started)
            raise
        build_recorder.emit('builder_tool', name=name, ok=result.get('ok', True),
                            seconds=time.monotonic() - started)
        print(json.dumps({'phase': 'builder', 'tool': name, 'ok': result.get('ok', True)}), flush=True)
        return result

    builder._dispatch = record_dispatch
    started = time.monotonic()
    try:
        result = builder.ask(request)
    except Exception as exc:
        result = {'ok': False, 'error': build_recorder.clean(f'{type(exc).__name__}: {exc}')}
    build_usage = usage_report(build_recorder, builder, time.monotonic() - started)
    save(root / 'builder_result.json', result)
    save(root / 'builder_usage.json', build_usage)
    if not result.get('ok'):
        save(root / 'status.json', {'phase': 'build_failed', 'result': result, 'builder_usage': build_usage})
        print(json.dumps({'build': result, 'usage': build_usage}, indent=2), flush=True)
        return 1
    decision = json.loads((root / 'release/decision_record.json').read_text())
    skill = root / 'release/SKILL.md'
    assert decision['request'] == request and not decision['review']['errors']
    assert decision['mode'] == 'skill' and skill.is_file(), 'Cartography pilot requires a published specialist skill'
    assert digest(skill) == decision['skill_sha256'], 'Published skill hash mismatch'
    save(root / 'status.json', {'phase': 'smoke_testing', 'builder_result': result,
         'builder_usage': build_usage, 'provisional_release': decision['provisional']})
    smoke_root = root / 'smoke'
    skills = smoke_root / 'skills'
    skills.mkdir(parents=True)
    selected_skill = skills / 'SKILL.md'
    shutil.copyfile(skill, selected_skill)
    smoke_recorder = UsageRecorder(root / 'smoke_events.jsonl', 'smoke')
    runtime = AgentRuntime(root=smoke_root, workspace=smoke_root / 'workspace',
                           data=smoke_root / 'data', skills=skills, recorder=smoke_recorder,
                           sandbox=True, readable_skills=(selected_skill,))
    synthetic_inputs(runtime.data)
    smoke_request = ('Create a concise cartographic brief of household connection coverage for the six '
                     'synthetic zones in Data/areas.geojson. Save coverage_map.png, coverage.csv '
                     '(columns area_id and coverage_pct), and brief.md in Workspace. Explain missing '
                     'values and distinguish zero coverage from unknown coverage. Treat coordinates '
                     'as schematic rather than real geography. Use only the supplied local data; '
                     'no web research is needed. Inspect the resulting map before finalizing.')
    (root / 'smoke_request.txt').write_text(smoke_request + '\n')
    agent = GeneralWebAgent.from_skill_file(selected_skill, runtime=runtime, max_steps=100,
             accounting_role='smoke', show_tool_activity=False, show_web_activity=False,
             show_memory_activity=False, experience_enabled=False)
    started = time.monotonic()
    try:
        answer = agent.ask(smoke_request)
        (root / 'smoke_response.md').write_text(answer + '\n')
        validation = check_smoke(runtime.workspace)
        validation['agent_status'] = agent.last_run_status
        validation['passed'] = validation['passed'] and agent.last_run_status == 'completed'
    except Exception as exc:
        validation = {'passed': False, 'error': smoke_recorder.clean(f'{type(exc).__name__}: {exc}')}
    smoke_usage = usage_report(smoke_recorder, agent, time.monotonic() - started)
    save(root / 'smoke_usage.json', smoke_usage)
    save(root / 'smoke_validation.json', validation)
    complete = build_usage['usage_complete'] and smoke_usage['usage_complete']
    summary = {'phase': 'finished', 'pilot_directory': str(root), 'build_published': True,
               'provisional_release': decision['provisional'],
               'accepted_sources': len(decision['accepted_sources']),
               'build_usage': build_usage, 'smoke_usage': smoke_usage, 'smoke_validation': validation,
               'combined_total_tokens': build_usage['total_tokens'] + smoke_usage['total_tokens'] if complete else None,
               'scope': 'Publication plus synthetic functional smoke test; not held-out benchmark validation.'}
    save(root / 'status.json', summary)
    print(json.dumps(summary, indent=2), flush=True)
    return 0 if validation['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
