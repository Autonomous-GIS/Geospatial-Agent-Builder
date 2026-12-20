#!/usr/bin/env python3
"""Run specialized-agent experiments in up to ten isolated question processes.

Questions and inputs are passed unchanged. Each invocation runs in a separate
process using this interpreter, and all output is stored under its question.
Process completion is not a judgment that the benchmark question was solved.
Default scheduling uses one worker per specialty; --task selections use
independent question workers, allowing targeted retries to run concurrently.
"""
from __future__ import annotations

import argparse
import ast
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import threading
import time
import uuid

BENCHMARK = Path(__file__).resolve().parent.parent
REPO = BENCHMARK.parent.parent
OUTPUT_NAME = 'Manual Specilized Agent'
AGENTS = {
    'Cartography': 'GIS Core Agents/cartography_agent.py',
    'Data_Management': 'GIS Core Agents/data_management_agent.py',
    'Disaster_Management': 'GIS Application Agents/disaster_management_agent.py',
    'Environmental_Science': 'GIS Application Agents/environmental_science_agent.py',
    'Hydrology': 'GIS Application Agents/hydrology_agent.py',
    'Public_Health': 'GIS Application Agents/public_health_agent.py',
    'Spatial_Analysis': 'GIS Core Agents/spatial_analysis_agent.py',
    'Spatial_Modeling': 'GIS Core Agents/spatial_modeling_agent.py',
    'Urban_Planning': 'GIS Application Agents/urban_planning_agent.py',
    'Web_GIS': 'GIS Core Agents/web_gis_agent.py',
}


def now():
    return datetime.now(timezone.utc).isoformat()


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def turn_limit(path):
    for node in ast.parse(Path(path).read_text()).body:
        if not isinstance(node, ast.Assign):
            continue
        for target in node.targets:
            names = list(target.elts) if isinstance(target, (ast.Tuple, ast.List)) else [target]
            values = list(node.value.elts) if isinstance(node.value, (ast.Tuple, ast.List)) else [node.value]
            for name, value in zip(names, values):
                if isinstance(name, ast.Name) and name.id in {'MAX_TURNS', 'MAX_MODEL_TURNS', 'MAX_TOOL_TURNS'}:
                    return ast.literal_eval(value)
    return None


def write_json(path, value):
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_text(json.dumps(value, indent=2) + '\n', encoding='utf8')
    temporary.replace(path)


def redact(text, key):
    if key:
        text = text.replace(key, '[REDACTED_API_KEY]')
    return re.sub(r'\bsk-(?:proj-)?[A-Za-z0-9_-]{15,}', '[REDACTED_API_KEY]', text)


def final_text(stdout):
    """Remove CLI bookkeeping, retaining the actual printed model response."""
    if stdout.startswith('Run ID:') and '\nApproved datasets:' in stdout:
        _, _, rest = stdout.partition('\nApproved datasets:')
        _, separator, answer = rest.partition('\n\n')
        if separator:
            stdout = answer
    trailers = ('Output folder:', 'Run manifest:', 'Internal output directory:',
                'Run artifacts:', 'Auditable run manifest:', 'Non-public run manifest:')
    for marker in trailers:
        prefix, separator, _ = stdout.rpartition('\n' + marker)
        if separator:
            stdout = prefix
    return stdout.strip()


class Experiment:
    def __init__(self, model, timeout=3600, run_id=None, specialties=None, tasks=None, workers=10,
                 output_name=OUTPUT_NAME, run_group='manual_experiment_runs'):
        self.run_id = run_id or (datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
                                 + '_' + uuid.uuid4().hex[:8])
        self.root = BENCHMARK / 'Temp' / run_group / self.run_id
        self.root.mkdir(parents=True, exist_ok=False)
        self.output_name = output_name
        self.model = model
        self.specialties = list(AGENTS) if specialties is None else list(dict.fromkeys(specialties))
        self.selected_tasks = None if tasks is None else list(dict.fromkeys(tasks))
        if self.selected_tasks is not None:
            self.specialties = list(dict.fromkeys(k.split('/')[0] for k in self.selected_tasks))
        self.workers = min(workers, len(self.selected_tasks) if self.selected_tasks is not None else len(self.specialties))
        self.timeout = timeout
        self.stop = threading.Event()
        self.lock = threading.Lock()
        self.tasks = {}
        self.started_at = now()
        self.key = os.environ.get('OPENAI_API_KEY', '')

    def snapshot(self, status='running'):
        counts = {}
        for task in self.tasks.values():
            state = task['execution_status']
            counts[state] = counts.get(state, 0) + 1
        write_json(self.root / 'status.json', {
            'run_id': self.run_id, 'runner_pid': os.getpid(),
            'started_at': self.started_at, 'updated_at': now(),
            'experiment_status': status, 'model_requested': self.model,
            'reasoning_effort': 'medium', 'workers': self.workers,
            'scheduling': ('independent selected-question workers' if self.selected_tasks is not None else
                           'one worker per specialty; five sequential questions per worker'),
            'python_executable': sys.executable, 'python_prefix': sys.prefix,
            'timeout_seconds_per_question': self.timeout,
            'counts': counts, 'tasks': self.tasks,
            'interpretation': 'Execution status only; scientific task success is not automatically evaluated.'})

    def update(self, key, **fields):
        with self.lock:
            self.tasks[key].update(fields)
            self.snapshot()
            event = {'time': now(), 'task': key, **fields}
            with (self.root / 'events.jsonl').open('a', encoding='utf8') as stream:
                stream.write(json.dumps(event) + '\n')
            print(f"{now()} {key}: {self.tasks[key]['execution_status']}", flush=True)

    def prepare(self):
        for specialty in self.specialties:
            script = self.agent_script(specialty)
            if not script.is_file():
                raise FileNotFoundError(script)
            for number in range(1, 6):
                key = f'{specialty}/Question_{number:02d}'
                if self.selected_tasks is not None and key not in self.selected_tasks:
                    continue
                question = BENCHMARK / specialty / f'Question_{number:02d}'
                prompt = question / 'question.txt'
                inputs = question / 'inputs'
                if not prompt.is_file() or not inputs.is_dir():
                    raise FileNotFoundError(question)
                self.tasks[key] = {
                    'execution_status': 'pending', 'question_solved': None,
                    'question_file': str(prompt), 'input_directory': str(inputs),
                    'agent_script': str(script), 'agent_sha256': sha(script),
                    'model_turn_limit': turn_limit(script),
                    'question_sha256': sha(prompt),
                    'input_sha256': {str(p.relative_to(inputs)): sha(p)
                                     for p in sorted(inputs.rglob('*')) if p.is_file()},
                    'output_directory': str(question / self.output_name / self.run_id)}
        self.snapshot('prepared')

    def agent_script(self, specialty):
        return REPO / 'Specialized Agents' / AGENTS[specialty]

    def extra_arguments(self, key):
        if key.startswith('Disaster_Management/'):
            return ['--incident-id', 'IDA-2021-RETROSPECTIVE-BENCHMARK', '--reasoning-effort', 'medium']
        if key.startswith('Hydrology/'):
            return ['--effort', 'medium']
        return ['--reasoning-effort', 'medium']

    def terminate(self, process):
        try:
            os.killpg(process.pid, signal.SIGTERM)
        except ProcessLookupError:
            return
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            process.wait()

    def run_question(self, key):
        task = self.tasks[key]
        output = Path(task['output_directory'])
        output.mkdir(parents=True, exist_ok=False)
        prompt = Path(task['question_file']).read_text(encoding='utf8')
        (output / 'question.txt').write_text(prompt, encoding='utf8')
        artifacts = output / 'artifacts'
        command = [sys.executable, '-u', task['agent_script'],
                   '--data-dir', task['input_directory'], '--output-dir', str(artifacts),
                   '--model', self.model, '--question', prompt]
        command += self.extra_arguments(key)
        env = os.environ.copy()
        env.update({'PYTHONUNBUFFERED': '1', 'PYTHONDONTWRITEBYTECODE': '1',
                    'MPLBACKEND': 'Agg', 'MPLCONFIGDIR': str(output / '.matplotlib'),
                    'OPENBLAS_NUM_THREADS': '1', 'OMP_NUM_THREADS': '1',
                    'MKL_NUM_THREADS': '1', 'NUMEXPR_NUM_THREADS': '1',
                    'CONDA_PREFIX': sys.prefix,
                    'PATH': str(Path(sys.executable).parent) + os.pathsep + env.get('PATH', '')})
        write_json(output / 'invocation.json', {
            'run_id': self.run_id, 'task': key, 'command': command,
            'model_requested': self.model, 'reasoning_effort': 'medium',
            'python_executable': sys.executable, 'agent_sha256': task['agent_sha256'],
            'model_turn_limit': task['model_turn_limit'],
            'question_sha256': task['question_sha256'], 'input_sha256': task['input_sha256'],
            'credentials': 'inherited from environment; never recorded',
            'question_passed_verbatim': True,
            'agent_executed_from_recorded_path': True})
        self.update(key, execution_status='running', started_at=now())
        started = time.monotonic()
        buffers = {'stdout': [], 'stderr': []}
        readers = []
        process = None
        state = 'failed'
        error = None
        try:
            process = subprocess.Popen(command, cwd=REPO, env=env, text=True,
                                       encoding='utf8', errors='replace',
                                       stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                       start_new_session=True)
            self.update(key, process_pid=process.pid)

            def pump(stream, name):
                with (output / f'{name}.log').open('w', encoding='utf8') as handle:
                    for line in stream:
                        line = redact(line, self.key)
                        handle.write(line)
                        handle.flush()
                        buffers[name].append(line)
                stream.close()

            for name in ('stdout', 'stderr'):
                reader = threading.Thread(target=pump, args=(getattr(process, name), name))
                reader.start()
                readers.append(reader)
            state = 'process_completed'
            while process.poll() is None:
                if self.stop.wait(0.5):
                    state = 'interrupted'
                    self.terminate(process)
                    break
                if time.monotonic() - started >= self.timeout:
                    state = 'timed_out'
                    self.terminate(process)
                    break
            if state == 'process_completed' and process.returncode != 0:
                state = 'failed'
        except Exception as exc:
            state = 'failed'
            error = redact(f'{type(exc).__name__}: {exc}', self.key)
            if process is not None and process.poll() is None:
                self.terminate(process)
        finally:
            for reader in readers:
                reader.join()
        stdout = ''.join(buffers['stdout'])
        response = final_text(stdout) if state == 'process_completed' else ''
        if response:
            (output / 'response.md').write_text(response + '\n', encoding='utf8')
        changed = [name for name, original in task['input_sha256'].items()
                   if not (Path(task['input_directory']) / name).is_file()
                   or sha(Path(task['input_directory']) / name) != original]
        question_unchanged = sha(task['question_file']) == task['question_sha256']
        agent_unchanged = sha(task['agent_script']) == task['agent_sha256']
        result = {
            'task': key, 'run_id': self.run_id, 'execution_status': state,
            'exit_code': process.returncode if process else None,
            'elapsed_seconds': round(time.monotonic() - started, 3),
            'finished_at': now(), 'model_requested': self.model,
            'response_saved': bool(response), 'question_solved': None,
            'error': error, 'changed_input_files': changed,
            'question_unchanged': question_unchanged, 'agent_unchanged': agent_unchanged,
            'artifact_files': [str(p.relative_to(output)) for p in sorted(artifacts.rglob('*'))
                               if p.is_file()],
            'interpretation': 'A zero exit code or final response does not certify scientific completion. Review response, logs and native agent manifests.'}
        write_json(output / 'result.json', result)
        self.update(key, **{k: v for k, v in result.items() if k not in {'task', 'run_id'}})

    def run_specialty(self, specialty):
        for number in range(1, 6):
            key = f'{specialty}/Question_{number:02d}'
            self.run_one(key)

    def run_one(self, key):
        if self.stop.is_set():
            self.update(key, execution_status='cancelled_before_start')
            return
        try:
            self.run_question(key)
        except Exception as exc:
            self.update(key, execution_status='runner_error',
                        error=redact(f'{type(exc).__name__}: {exc}', self.key))

    def run(self):
        self.snapshot()
        with ThreadPoolExecutor(max_workers=self.workers) as pool:
            futures = ([pool.submit(self.run_one, key) for key in self.selected_tasks]
                       if self.selected_tasks is not None else
                       [pool.submit(self.run_specialty, specialty) for specialty in self.specialties])
            for future in as_completed(futures):
                future.result()
        self.snapshot('interrupted' if self.stop.is_set() else 'finished')
        states = [t['execution_status'] for t in self.tasks.values()]
        return 0 if all(s == 'process_completed' for s in states) else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model', required=True, help='Exact model ID; no automatic substitution')
    parser.add_argument('--timeout', type=int, default=3600, help='Seconds per question (default: 3600)')
    parser.add_argument('--dry-run', action='store_true', help='Write the plan without agent/API calls')
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument('--specialty', action='append', choices=list(AGENTS),
                        help='Run only this specialty (repeatable); default runs all ten')
    selection.add_argument('--task', action='append',
                           choices=[f'{s}/Question_{n:02d}' for s in AGENTS for n in range(1, 6)],
                           help='Run only this question (repeatable), with independent question workers')
    parser.add_argument('--workers', type=int, default=10, help='Maximum concurrent workers (default: 10)')
    args = parser.parse_args()
    if args.timeout <= 0:
        parser.error('--timeout must be positive')
    if not 1 <= args.workers <= 10:
        parser.error('--workers must be between 1 and 10')
    if sys.version_info < (3, 11):
        parser.error('Python >=3.11 required; use the gis_skill_builder conda environment')
    # Import and parse only; never execute/source shell text from .env.
    from dotenv import load_dotenv
    load_dotenv(REPO / '.env', override=False)
    if not args.dry_run and not os.environ.get('OPENAI_API_KEY'):
        parser.error('OPENAI_API_KEY is missing from the environment and project .env')
    experiment = Experiment(args.model, args.timeout, specialties=args.specialty,
                            tasks=args.task, workers=args.workers)
    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, lambda *_: experiment.stop.set())
    experiment.prepare()
    print('Experiment directory:', experiment.root, flush=True)
    print('Model:', args.model, '| workers:', experiment.workers,
          '| questions:', len(experiment.tasks), flush=True)
    if args.dry_run:
        experiment.snapshot('dry_run')
        return 0
    return experiment.run()


if __name__ == '__main__':
    raise SystemExit(main())
