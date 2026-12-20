#!/usr/bin/env python3
"""Run the five Cartography questions with one frozen builder-generated skill."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import signal
import sys

from dotenv import load_dotenv
from run_manual_experiments import Experiment, REPO, sha

WORKER = Path(__file__).resolve().with_name('automated_agent_worker.py')


class AutomatedCartographyExperiment(Experiment):
    def __init__(self, skill, workers=5, timeout=3600):
        self.skill = Path(skill).resolve(strict=True)
        self.skill_hash = sha(self.skill)
        self.base_hash = sha(REPO / 'Agent-builder/Base agent/general_agent.py')
        super().__init__('gpt-6-luna', timeout=timeout,
            tasks=[f'Cartography/Question_{i:02d}' for i in range(1, 6)], workers=workers,
            output_name='Automated Specilized Agent', run_group='automated_experiment_runs')

    def agent_script(self, specialty):
        return WORKER

    def extra_arguments(self, key):
        return ['--skill', str(self.skill)]

    def prepare(self):
        super().prepare()
        for task in self.tasks.values():
            task.update(condition='automated_specialized_agent', frozen_skill=str(self.skill),
                        skill_sha256=self.skill_hash, base_agent_sha256=self.base_hash,
                        reasoning_effort='medium', experience_enabled=False)
        self.snapshot('prepared')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--skill', type=Path, required=True)
    parser.add_argument('--workers', type=int, default=5)
    parser.add_argument('--timeout', type=int, default=3600)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    if not 1 <= args.workers <= 5 or args.timeout <= 0:
        parser.error('Use 1–5 workers and a positive timeout')
    load_dotenv(REPO / '.env', override=False)
    decision_file = args.skill.parent / 'decision_record.json'
    decision = json.loads(decision_file.read_text())
    if decision.get('mode') != 'skill' or sha(args.skill) != decision.get('skill_sha256'):
        parser.error('Skill does not match the frozen published build')
    experiment = AutomatedCartographyExperiment(args.skill, args.workers, args.timeout)
    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, lambda *_: experiment.stop.set())
    experiment.prepare()
    print('Automated experiment directory:', experiment.root, flush=True)
    print('Questions: 5 | workers:', experiment.workers, '| maximum turns: 100', flush=True)
    print('Frozen skill SHA-256:', experiment.skill_hash, flush=True)
    if args.dry_run:
        experiment.snapshot('dry_run')
        return 0
    return experiment.run()


if __name__ == '__main__':
    raise SystemExit(main())
