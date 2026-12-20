#!/usr/bin/env python3
"""Prepare or build all ten specialties with the independent no-policy builder.

Only the canonical role requests are read. Benchmark questions, data and answers
are never opened or supplied to builders. Research/releases remain local.
"""
from __future__ import annotations

import argparse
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

from dotenv import load_dotenv

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
REQUEST_FILE = REPO / 'Agent-builder/Benchmark/Temp/agent_build_requests.txt'
WORKER = HERE / 'measured_build_worker.py'
SPECIALTIES = ('Cartography', 'GIS Data Management', 'Spatial Analysis', 'Spatial Modeling', 'Web GIS',
               'Urban Planning', 'Hydrology', 'Environmental Science', 'Public Health',
               'Disaster Management')


def now():
    return datetime.now(timezone.utc).isoformat()


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save(path, value):
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_text(json.dumps(value, indent=2) + '\n')
    temporary.replace(path)


def redact(text, key):
    text = text.replace(key, '[REDACTED_API_KEY]') if key else text
    return re.sub(r'\bsk-(?:proj-)?[A-Za-z0-9_-]{15,}', '[REDACTED_API_KEY]', text)


def requests():
    lines = [line.strip() for line in REQUEST_FILE.read_text().splitlines() if line.strip()]
    expected = [f'Build a GIS agent specializing in {s}.' for s in SPECIALTIES]
    if lines != expected:
        raise ValueError('Canonical request file differs from the ten approved one-sentence requests')
    return [{'specialty': s, 'slug': re.sub(r'[^a-z0-9]+', '_', s.lower()).strip('_'),
             'request': request} for s, request in zip(SPECIALTIES, lines)]


class Batch:
    def __init__(self, root, workers=3, timeout=7200):
        self.root = Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=False)
        self.workers, self.timeout = workers, timeout
        self.stop = threading.Event()
        self.lock = threading.Lock()
        self.key = os.environ.get('OPENAI_API_KEY', '')
        self.started_at = now()
        self.jobs = {item['slug']: {**item, 'status': 'pending',
                                  'job_directory': str(self.root / 'agents' / item['slug'])}
                     for item in requests()}

    def snapshot(self, phase='running'):
        counts = {}
        for job in self.jobs.values():
            counts[job['status']] = counts.get(job['status'], 0) + 1
        save(self.root / 'status.json', {'phase': phase, 'runner_pid': os.getpid(),
             'started_at': self.started_at, 'updated_at': now(), 'workers': self.workers,
             'python_executable': sys.executable, 'python_prefix': sys.prefix,
             'condition': 'automated_no_policy_specialist',
             'builder_directory': str(HERE),
             'model': 'gpt-6-luna', 'reasoning_effort': 'medium', 'maximum_steps': 100,
             'timeout_seconds_per_build': self.timeout,
             'counts': counts, 'jobs': self.jobs,
             'scope': 'Role-only construction; no benchmark questions, data, answers or smoke tests supplied.'})

    def update(self, slug, **fields):
        with self.lock:
            self.jobs[slug].update(fields)
            self.snapshot()
            with (self.root / 'events.jsonl').open('a') as stream:
                stream.write(json.dumps({'time': now(), 'slug': slug, **fields}) + '\n')
            print(f'{now()} {slug}: {self.jobs[slug]["status"]}', flush=True)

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

    def run_one(self, slug):
        if self.stop.is_set():
            self.update(slug, status='cancelled_before_start')
            return
        job = self.jobs[slug]
        logs = self.root / 'logs' / slug
        logs.mkdir(parents=True)
        command = [sys.executable, '-u', str(WORKER), '--request', job['request'],
                   '--job-dir', job['job_directory'], '--max-steps', '100']
        save(logs / 'invocation.json', {'command': command, 'request': job['request'],
             'python_executable': sys.executable, 'maximum_steps': 100,
             'worker_sha256': sha(WORKER), 'benchmark_material_supplied': False})
        environment = os.environ.copy()
        environment.update(PYTHONDONTWRITEBYTECODE='1', PYTHONUNBUFFERED='1',
                           OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1')
        self.update(slug, status='running', started_at=now(), logs_directory=str(logs))
        start = time.monotonic()
        process = None
        readers = []
        state = 'failed'
        error = None
        try:
            process = subprocess.Popen(command, cwd=REPO, env=environment, text=True,
                       encoding='utf8', errors='replace', stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, start_new_session=True)
            self.update(slug, process_pid=process.pid)

            def pump(stream, name):
                with (logs / f'{name}.log').open('w') as handle:
                    for line in stream:
                        handle.write(redact(line, self.key))
                        handle.flush()
                stream.close()

            for name in ['stdout', 'stderr']:
                reader = threading.Thread(target=pump, args=(getattr(process, name), name))
                reader.start(); readers.append(reader)
            while process.poll() is None:
                if self.stop.wait(0.5):
                    state = 'interrupted'; self.terminate(process); break
                if time.monotonic() - start >= self.timeout:
                    state = 'timed_out'; self.terminate(process); break
            if process.returncode == 0:
                record = json.loads((Path(job['job_directory']) / 'status.json').read_text())
                if record['phase'] == 'published' and record['verification']['passed']:
                    state = 'published'
                    self.update(slug, mode=record['verification']['mode'],
                                provisional=record['verification']['provisional'],
                                accepted_sources=record['verification']['accepted_sources'],
                                usage=record['usage'], output=record['output'])
        except Exception as exc:
            error = redact(f'{type(exc).__name__}: {exc}', self.key)
            if process is not None and process.poll() is None:
                self.terminate(process)
        finally:
            for reader in readers:
                reader.join()
        self.update(slug, status=state, exit_code=process.returncode if process else None,
                    error=error, finished_at=now(), elapsed_seconds=round(time.monotonic() - start, 3))

    def run(self):
        self.snapshot()
        with ThreadPoolExecutor(max_workers=self.workers) as pool:
            futures = [pool.submit(self.run_one, slug) for slug in self.jobs]
            for future in as_completed(futures):
                future.result()
        self.snapshot('interrupted' if self.stop.is_set() else 'finished')
        return 0 if all(j['status'] == 'published' for j in self.jobs.values()) else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers', type=int, default=3)
    parser.add_argument('--timeout', type=int, default=7200)
    parser.add_argument('--run-dir', type=Path)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    if not 1 <= args.workers <= 10 or args.timeout <= 0:
        parser.error('Use 1–10 workers and a positive timeout')
    load_dotenv(REPO / '.env', override=False)
    if not args.dry_run and not os.environ.get('OPENAI_API_KEY'):
        parser.error('OPENAI_API_KEY is missing')
    run_id = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '_' + uuid.uuid4().hex[:8]
    root = args.run_dir or REPO / 'Agent-builder/Benchmark/Temp/data/no_policy_agent_build_batches' / run_id
    batch = Batch(root, args.workers, args.timeout)
    sources = [HERE / p for p in ['builder.py', 'research.py', 'INSTRUCTIONS.md',
                                'build_metrics.py', 'measured_build_worker.py', 'build_agents.py']]
    sources += [HERE.parent / 'Base agent' / p for p in ['general_agent.py', 'agent_runtime.py']]
    save(batch.root / 'source_lock.json', {'source_sha256': {str(p): sha(p) for p in sources},
         'request_file_sha256': sha(REQUEST_FILE), 'python_executable': sys.executable,
         'model': 'gpt-6-luna', 'reasoning_effort': 'medium', 'maximum_steps': 100,
         'workers': args.workers, 'cartography_excluded': False,
         'empirical_policy_catalog_supplied': False, 'curated_giscience_guidance_supplied': False,
         'condition': 'automated_no_policy_specialist', 'builder_directory': str(HERE)})
    save(batch.root / 'requests.json', requests())
    save(batch.root / 'build_plan.json', {
        'condition': 'automated_no_policy_specialist',
        'builder': str(HERE / 'builder.py'), 'workers': args.workers,
        'maximum_steps': 100, 'reasoning_effort': 'medium', 'benchmark_material_supplied': False,
        'jobs': [{**job, 'release_directory': str(Path(job['job_directory']) / 'release'),
                  'research_directory': str(Path(job['job_directory']) / 'research'),
                  'command': [sys.executable, '-u', str(WORKER), '--request', job['request'],
                              '--job-dir', job['job_directory'], '--max-steps', '100']}
                 for job in batch.jobs.values()]})
    for item in requests():
        plan = batch.root / 'requests' / (item['slug'] + '.txt')
        plan.parent.mkdir(exist_ok=True)
        plan.write_text(item['request'] + '\n')
    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, lambda *_: batch.stop.set())
    print('Build batch directory:', batch.root, flush=True)
    print('Jobs: 10 | workers:', args.workers, '| maximum turns: 100', flush=True)
    if args.dry_run:
        batch.snapshot('dry_run')
        return 0
    return batch.run()


if __name__ == '__main__':
    raise SystemExit(main())
