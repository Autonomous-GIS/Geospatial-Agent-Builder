#!/usr/bin/env python3
"""Run the remaining 45 questions with nine frozen builder releases."""
import argparse
import json
import os
from pathlib import Path
import shutil
import signal

from dotenv import load_dotenv
from run_manual_experiments import Experiment, REPO, sha, write_json

WORKER = Path(__file__).with_name('automated_agent_worker.py').resolve()
MAPPING = {'Data_Management': 'gis_data_management', 'Spatial_Analysis': 'spatial_analysis',
           'Spatial_Modeling': 'spatial_modeling', 'Web_GIS': 'web_gis',
           'Urban_Planning': 'urban_planning', 'Hydrology': 'hydrology',
           'Environmental_Science': 'environmental_science', 'Public_Health': 'public_health',
           'Disaster_Management': 'disaster_management'}


class AutomatedExperiment(Experiment):
    def __init__(self, batch, workers=10, timeout=7200):
        self.batch = batch.resolve(strict=True)
        status = json.loads((self.batch / 'status.json').read_text())
        if status['phase'] != 'finished' or len(status['jobs']) != 9:
            raise ValueError('Require the completed nine-specialist batch')
        self.releases = {}
        for specialty, slug in MAPPING.items():
            job = status['jobs'][slug]
            release = Path(job['job_directory']) / 'release'
            decision = json.loads((release / 'decision_record.json').read_text())
            if (job['status'] != 'published' or decision['mode'] != 'skill'
                    or decision['review']['errors']
                    or sha(release / 'SKILL.md') != decision['skill_sha256']):
                raise ValueError(f'Invalid published release: {specialty}')
            self.releases[specialty] = release
        # Round-robin question selection starts one question per specialty first.
        tasks = [f'{s}/Question_{n:02d}' for n in range(1, 6) for s in MAPPING]
        super().__init__('gpt-6-luna', timeout=timeout, tasks=tasks, workers=workers,
                         output_name='Automated Specilized Agent', run_group='automated_experiment_runs')

    def agent_script(self, specialty):
        return WORKER

    def extra_arguments(self, key):
        specialty = key.split('/')[0]
        return ['--skill', str(self.root / 'frozen_builds' / specialty / 'SKILL.md'),
                '--specialty', specialty]

    def prepare(self):
        for specialty, release in self.releases.items():
            frozen = self.root / 'frozen_builds' / specialty
            frozen.mkdir(parents=True)
            for name in ('SKILL.md', 'decision_record.json'):
                shutil.copy2(release / name, frozen / name)
        super().prepare()
        for key, task in self.tasks.items():
            specialty = key.split('/')[0]
            skill = self.root / 'frozen_builds' / specialty / 'SKILL.md'
            if task['model_turn_limit'] != 100:
                raise ValueError('Every evaluation must have a 100-step limit')
            task.update(condition='automated_specialized_agent', frozen_skill=str(skill),
                        skill_sha256=sha(skill), source_release=str(self.releases[specialty]),
                        base_agent_sha256=sha(REPO / 'Agent-builder/Base agent/general_agent.py'),
                        reasoning_effort='medium', experience_enabled=False)
        prior = self.root.parent / '20261112T153053Z_09301391'
        previous = json.loads((prior / 'status.json').read_text())
        if len(previous['tasks']) != 5 or any(t['execution_status'] != 'process_completed' for t in previous['tasks'].values()):
            raise ValueError('Expected five completed Cartography runs')
        write_json(self.root / 'existing_cartography.json', {
            'run_directory': str(prior), 'reused_completed_questions': 5,
            'files_sha256': {str(p): sha(p) for p in prior.rglob('*') if p.is_file()}})
        write_json(self.root / 'source_lock.json', {
            'batch_directory': str(self.batch), 'workers': self.workers, 'maximum_steps': 100,
            'source_sha256': {str(p): sha(p) for p in [WORKER, Path(__file__).resolve(),
                Path(__file__).with_name('run_manual_experiments.py').resolve(),
                REPO / 'Agent-builder/Base agent/general_agent.py',
                REPO / 'Agent-builder/Base agent/agent_runtime.py']}})
        self.snapshot('prepared')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--build-batch', type=Path, required=True)
    p.add_argument('--workers', type=int, default=10)
    p.add_argument('--timeout', type=int, default=7200)
    p.add_argument('--dry-run', action='store_true')
    args = p.parse_args()
    if not 1 <= args.workers <= 10 or args.timeout <= 0:
        p.error('Use 1–10 workers and positive timeout')
    load_dotenv(REPO / '.env', override=False)
    if not args.dry_run and not os.environ.get('OPENAI_API_KEY'):
        p.error('Missing OPENAI_API_KEY')
    exp = AutomatedExperiment(args.build_batch, args.workers, args.timeout)
    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, lambda *_: exp.stop.set())
    exp.prepare()
    print('Experiment directory:', exp.root, flush=True)
    print('45 questions | workers:', exp.workers, '| maximum steps: 100 | model: gpt-6-luna', flush=True)
    if args.dry_run:
        exp.snapshot('dry_run')
        return 0
    return exp.run()


if __name__ == '__main__':
    raise SystemExit(main())
