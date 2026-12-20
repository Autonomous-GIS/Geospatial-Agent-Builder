#!/usr/bin/env python3
"""Evaluate one frozen, builder-generated skill with the unchanged Base Agent."""
from __future__ import annotations

import argparse
import contextlib
import hashlib
import json
from pathlib import Path
import shutil
import sys
import time

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / 'Agent-builder/Base agent'))
sys.path.insert(0, str(REPO / 'Agent-builder/Agent Builder - No-Policy'))
from build_metrics import UsageRecorder, usage_report, save
from agent_runtime import AgentRuntime
from general_agent import GeneralWebAgent, MODEL

MAX_MODEL_TURNS = 100
REASONING_EFFORT = 'medium'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--question', required=True)
    parser.add_argument('--data-dir', type=Path, required=True)
    parser.add_argument('--output-dir', type=Path, required=True)
    parser.add_argument('--model', required=True)
    parser.add_argument('--skill', type=Path, required=True)
    parser.add_argument('--specialty', default='Cartography')
    args = parser.parse_args()
    if args.model != MODEL:
        parser.error(f'The Base Agent is fixed to {MODEL}')
    source = args.data_dir.resolve(strict=True)
    skill = args.skill.resolve(strict=True)
    root = args.output_dir.resolve()
    root.mkdir(parents=True, exist_ok=False)
    skills = root / 'skills'
    selected = skills / 'specialist' / 'SKILL.md'
    selected.parent.mkdir(parents=True)
    shutil.copyfile(skill, selected)
    recorder = UsageRecorder(root / 'events.jsonl', 'automated_no_policy_specialist')
    runtime = AgentRuntime(root=root, workspace=root / 'workspace', data=root / 'data',
                           skills=skills, recorder=recorder, sandbox=True,
                           readable_skills=(selected,))
    hashes = {}
    for path in sorted(source.rglob('*')):
        if not path.is_file():
            continue
        if path.is_symlink():
            raise ValueError('Task inputs must be real files, not symlinks')
        relative = path.relative_to(source)
        target = runtime.data / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)
        hashes[str(relative)] = sha(path)
        assert sha(target) == hashes[str(relative)]
    save(root / 'evaluation_config.json', {
        'condition': f'Base Agent plus frozen no-policy builder-generated {args.specialty} SKILL.md',
        'specialty': args.specialty,
        'source_skill': str(skill), 'skill_sha256': sha(skill),
        'loaded_skill_sha256': sha(selected), 'input_sha256': hashes,
        'source_input_directory': str(source), 'isolated_data_directory': str(runtime.data),
        'base_agent_sha256': sha(REPO / 'Agent-builder/Base agent/general_agent.py'),
        'runtime_sha256': sha(REPO / 'Agent-builder/Base agent/agent_runtime.py'),
        'python_executable': sys.executable, 'python_prefix': sys.prefix,
        'model': MODEL, 'reasoning_effort': REASONING_EFFORT,
        'maximum_steps': MAX_MODEL_TURNS, 'experience_enabled': False,
        'question_passed_verbatim': True, 'readonly_input_mount': True,
        'other_questions_and_manual_results_mounted': False})
    agent = GeneralWebAgent.from_skill_file(selected, runtime=runtime,
            max_steps=MAX_MODEL_TURNS, reasoning_effort=REASONING_EFFORT, accounting_role='automated_no_policy_specialist',
            show_tool_activity=False, show_web_activity=False, show_memory_activity=False,
            experience_enabled=False)
    started = time.monotonic()
    answer = ''
    error = None
    try:
        # Keep progress and native status text in stderr; stdout is the final answer.
        with contextlib.redirect_stdout(sys.stderr):
            answer = agent.ask(args.question)
    except Exception as exc:
        error = recorder.clean(f'{type(exc).__name__}: {exc}')
        print(error, file=sys.stderr, flush=True)
    usage = usage_report(recorder, agent, time.monotonic() - started)
    save(root / 'usage.json', usage)
    completed = error is None and bool(answer.strip()) and agent.last_run_status == 'completed'
    if answer:
        (root / ('agent_answer.md' if completed else 'partial_response.md')).write_text(answer + '\n')
    integrity = {
        'original_inputs_unchanged': all(sha(source / p) == h for p, h in hashes.items()),
        'copied_inputs_unchanged': all(sha(runtime.data / p) == h for p, h in hashes.items()),
        'frozen_skill_unchanged': sha(skill) == sha(selected)}
    save(root / 'agent_result.json', {
        'execution_status': 'process_completed' if completed else 'failed_or_incomplete',
        'agent_status': getattr(agent, 'last_run_status', 'initialization'),
        'error': error, 'question_solved': None, 'usage': usage, 'integrity': integrity,
        'scope': 'Execution and API usage only; no automatic scientific score.'})
    if completed:
        print(answer, flush=True)
        print('\nRun artifacts:', root, flush=True)
    return 0 if completed and all(integrity.values()) else 1


if __name__ == '__main__':
    raise SystemExit(main())
