#!/usr/bin/env python3
"""Index explicitly selected experiment runs; later runs supersede earlier ones.

This reports process outcomes and captured responses, not scientific grades.
"""
import argparse
from collections import Counter
from datetime import datetime, timezone
import json
import os
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent / 'manual_experiment_runs'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', action='append', required=True,
                        help='Run ID, repeat in chronological order; later attempts take precedence')
    args = parser.parse_args()
    selected = {}
    attempts = {}
    for run_id in args.run:
        if Path(run_id).name != run_id:
            parser.error('Supply run IDs rather than paths')
        status = json.loads((ROOT / run_id / 'status.json').read_text())
        if status['experiment_status'] not in {'finished', 'interrupted'}:
            parser.error(f'{run_id} is not finished; wait before building the final index')
        for key, task in status['tasks'].items():
            row = {'run_id': run_id, **task}
            attempts.setdefault(key, []).append(row)
            selected[key] = row
    records = []
    for key, task in sorted(selected.items()):
        output = Path(task['output_directory'])
        removed = task.get('output_removed', False)
        row = {'question': key, 'latest_run_id': task['run_id'],
               'execution_status': task['execution_status'],
               'model_turn_limit': task.get('model_turn_limit'),
               'exit_code': task.get('exit_code'), 'question_solved': None,
               'response': str(output / 'response.md') if (output / 'response.md').is_file() else None,
               'stdout': str(output / 'stdout.log') if not removed else None,
               'stderr': str(output / 'stderr.log') if not removed else None,
               'result': str(output / 'result.json') if not removed else None,
               'output_directory': str(output), 'output_removed': removed,
               'artifact_count': len(task.get('artifact_files', [])),
               'elapsed_seconds': task.get('elapsed_seconds'),
               'inputs_unchanged': not bool(task.get('changed_input_files')),
               'question_unchanged': task.get('question_unchanged'),
               'agent_unchanged_during_attempt': task.get('agent_unchanged'),
               'attempts': [{'run_id': a['run_id'], 'execution_status': a['execution_status'],
                             'output_directory': a['output_directory'],
                             'agent_sha256': a['agent_sha256'],
                             'output_removed': a.get('output_removed', False)} for a in attempts[key]]}
        records.append(row)
    counts = dict(Counter(x['execution_status'] for x in records))
    summary = {'generated_at': datetime.now(timezone.utc).isoformat(),
               'source_runs': args.run, 'unique_questions': len(records),
               'total_attempts': sum(len(v) for v in attempts.values()),
               'latest_attempt_counts': counts,
               'responses_saved': sum(bool(x['response']) for x in records),
               'outputs_removed': sum(x['output_removed'] for x in records),
               'historical_outputs_removed': sum(bool(a.get('output_removed')) for group in attempts.values() for a in group),
               'input_integrity_passed': all(x['inputs_unchanged'] for x in records),
               'interpretation': 'Execution outcomes only. Final model responses may be blocked or partial; no scientific success grades assigned.',
               'questions': records}
    destination = ROOT / args.run[0]
    def link(path):
        return quote(os.path.relpath(path, destination), safe='/')
    (destination / 'combined_summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    lines = ['# Manual specialized-agent experiment results', '',
             f"{len(records)} questions; {summary['total_attempts']} preserved attempts; "
             f"{summary['responses_saved']} latest attempts have a captured final response.", '',
             'Latest process outcomes: ' + ', '.join(f'{k}: {v}' for k, v in counts.items()) + '.', '',
             '**These are execution outcomes, not scientific success grades.** '
             'A completed process may return a blocked/partial answer. Failed outputs are retained '
             'unless explicitly removed. No failed execution is presented as a model answer.', '',
             'The initial experiment used ten concurrent specialty workers. Hydrology was retried '
             'separately after an API-schema compatibility fix; earlier failures remain available. '
             'Model: `gpt-6-luna`; reasoning: agent/model default. '
             'Interpreter: `/bigdata/s0/abk6234/conda_envs/gis_skill_builder/bin/python`.', '',
             'Turn limits are recorded per attempt when available. The selected-question '
             'rerun uses 100 model turns; retained earlier responses keep their original run settings.', '',
             '| Question | Latest process outcome | Response | Files and diagnostics |',
             '| --- | --- | --- | --- |']
    for row in records:
        response = f"[Response]({link(row['response'])})" if row['response'] else 'No final response'
        output = row['output_directory']
        files = ('Removed at user request (turn budget exhausted)' if row['output_removed'] else
                 f'[Files]({link(output)}) · [Result]({link(row["result"])}) · '
                 f'[stdout]({link(row["stdout"])}) · [stderr]({link(row["stderr"])})')
        lines.append(f'| {row["question"]} | {row["execution_status"]} | {response} | {files} |')
    lines += ['', 'Full per-question attempts, hashes and artifact counts are in '
              '[combined_summary.json](combined_summary.json). Source task inputs are unchanged.', '']
    (destination / 'RESULTS.md').write_text('\n'.join(lines))
    print(json.dumps({k: v for k, v in summary.items() if k != 'questions'}, indent=2))
    print('Index:', destination / 'RESULTS.md')


if __name__ == '__main__':
    main()
