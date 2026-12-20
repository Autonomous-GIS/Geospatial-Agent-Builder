#!/usr/bin/env python3
"""One isolated no-policy Agent Builder job with API-reported token accounting."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
import time

from builder import AgentBuilder
from build_metrics import UsageRecorder, digest, save, usage_report
from agent_runtime import instrument_client
from general_agent import load_skill, build_system_prompt


def validate_release(output, request):
    record_path = output / 'decision_record.json'
    record = json.loads(record_path.read_text())
    if record.get('request') != request or record['review']['errors']:
        raise ValueError('Published record does not match the request or contains review errors')
    mode = record.get('mode')
    if mode == 'skill':
        skill = output / 'SKILL.md'
        if digest(skill) != record['skill_sha256']:
            raise ValueError('Published skill hash mismatch')
        markdown, path = load_skill(str(skill))
        if not markdown.strip() or markdown not in build_system_prompt(markdown):
            raise ValueError('Published skill did not load into the Base Agent prompt')
    elif mode == 'base_only':
        if (output / 'SKILL.md').exists():
            raise ValueError('Base-only decision unexpectedly produced a skill')
    else:
        raise ValueError('Unknown published mode')
    if record.get('baseline') != 'LLM-directed; no empirical policy lookup or supplied GIScience foundation':
        raise ValueError('Release is not from the no-policy builder')
    return {'passed': True, 'mode': mode, 'provisional': bool(record['provisional']),
            'review_warnings': record['review']['warnings'], 'limitations': record['limitations'],
            'accepted_sources': len(record['accepted_sources']),
            'skill_sha256': record.get('skill_sha256'),
            'base_skill_loader_checked': mode == 'skill',
            'scope': 'Publication, integrity and skill-loading checks; no benchmark execution or scientific grading.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--request', required=True)
    parser.add_argument('--job-dir', type=Path, required=True)
    parser.add_argument('--max-steps', type=int, default=100)
    args = parser.parse_args()
    if not 3 <= args.max_steps <= 100:
        parser.error('--max-steps must be between 3 and 100')
    root = args.job_dir.resolve()
    root.mkdir(parents=True, exist_ok=False)
    output = root / 'release'
    (root / 'request.txt').write_text(args.request + '\n')
    save(root / 'status.json', {'phase': 'building', 'request': args.request,
                              'python_executable': sys.executable, 'python_prefix': sys.prefix})
    recorder = UsageRecorder(root / 'events.jsonl', 'builder')
    builder = AgentBuilder(output=output, workspace=root / 'research', max_steps=args.max_steps,
                           reasoning_effort='medium',
                           accounting_role='builder', show_tool_activity=False,
                           show_web_activity=False, show_memory_activity=False)
    builder.runtime_for_build.recorder = recorder
    instrument_client(builder.client, recorder, 'builder')
    dispatch = builder._dispatch

    def record_dispatch(name, arguments):
        started = time.monotonic()
        try:
            result = dispatch(name, arguments)
        except Exception as exc:
            recorder.emit('builder_tool', name=name, ok=False, error=type(exc).__name__,
                          seconds=time.monotonic() - started)
            raise
        recorder.emit('builder_tool', name=name, ok=result.get('ok', True),
                      seconds=time.monotonic() - started)
        print(json.dumps({'tool': name, 'ok': result.get('ok', True)}), flush=True)
        return result

    builder._dispatch = record_dispatch
    started = time.monotonic()
    try:
        result = builder.ask(args.request)
    except Exception as exc:
        result = {'ok': False, 'error': recorder.clean(f'{type(exc).__name__}: {exc}')}
    usage = usage_report(recorder, builder, time.monotonic() - started)
    # Builder calls have their own event kind; include them in the aggregate tool metrics.
    tools = [e for e in recorder.events if e['kind'] == 'builder_tool']
    usage['tool_calls'] += len(tools)
    usage['failed_tool_calls'] += sum(not e['ok'] for e in tools)
    usage['tool_runtime_seconds'] += sum(e['seconds'] for e in tools)
    save(root / 'usage.json', usage)
    save(root / 'build_result.json', result)
    verification = {'passed': False, 'error': 'No published release'}
    if result.get('ok'):
        try:
            verification = validate_release(output, args.request)
        except Exception as exc:
            verification = {'passed': False, 'error': recorder.clean(f'{type(exc).__name__}: {exc}')}
    save(root / 'verification.json', verification)
    complete = bool(result.get('ok') and verification['passed'])
    status = {'phase': 'published' if complete else 'failed', 'request': args.request,
              'output': str(output), 'result': result, 'verification': verification, 'usage': usage}
    save(root / 'status.json', status)
    print(json.dumps({'phase': status['phase'], 'output': str(output), 'usage': usage,
                      'verification': verification}, indent=2), flush=True)
    return 0 if complete else 1


if __name__ == '__main__':
    raise SystemExit(main())
