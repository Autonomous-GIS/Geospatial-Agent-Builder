#!/usr/bin/env python3
"""Summarize execution, outputs and API usage for a multi-specialist skill evaluation."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import json
import os
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent / 'no_policy_experiment_runs'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', required=True)
    args = parser.parse_args()
    if Path(args.run).name != args.run:
        parser.error('Supply a run ID, not a path')
    root = ROOT / args.run
    status = json.loads((root / 'status.json').read_text())
    if status['experiment_status'] not in {'finished', 'interrupted'}:
        parser.error('The experiment is still running')
    rows = []
    for key, task in sorted(status['tasks'].items()):
        output = Path(task['output_directory'])
        artifacts = output / 'artifacts'
        usage_file = artifacts / 'usage.json'
        usage = json.loads(usage_file.read_text()) if usage_file.exists() else {}
        agent_file = artifacts / 'agent_result.json'
        agent_result = json.loads(agent_file.read_text()) if agent_file.exists() else {}
        config_file = artifacts / 'evaluation_config.json'
        config = json.loads(config_file.read_text()) if config_file.exists() else {}
        rows.append({
            'question': key, 'execution_status': task['execution_status'],
            'agent_status': agent_result.get('agent_status'), 'question_solved': None,
            'response': str(output / 'response.md') if (output / 'response.md').is_file() else None,
            'output_directory': str(output), 'workspace': str(artifacts / 'workspace'),
            'usage_file': str(usage_file), 'usage': usage,
            'elapsed_seconds': task.get('elapsed_seconds'),
            'skill_sha256': config.get('skill_sha256'), 'base_agent_sha256': config.get('base_agent_sha256'),
            'integrity': agent_result.get('integrity'), 'error': agent_result.get('error'),
            'generated_files': [str(p.relative_to(artifacts / 'workspace'))
                                for p in sorted((artifacts / 'workspace').rglob('*'))
                                if p.is_file() and '_tmp' not in p.parts and '_executed' not in p.parts]})
    complete = all(r['usage'].get('usage_complete', False) for r in rows)
    def total(field):
        return sum(r['usage'].get(field, 0) or 0 for r in rows)
    summary = {'generated_at': datetime.now(timezone.utc).isoformat(), 'run_id': args.run,
               'condition': 'Base Agent plus frozen no-policy builder-generated specialty skills',
               'questions': rows, 'question_count': len(rows), 'workers': status['workers'],
               'model': status['model_requested'], 'reasoning_effort': 'medium', 'maximum_turns': 100,
               'execution_counts': dict(Counter(r['execution_status'] for r in rows)),
               'responses_saved': sum(bool(r['response']) for r in rows),
               'usage_complete': complete,
               'input_tokens': total('input_tokens') if complete else None,
               'output_tokens': total('output_tokens') if complete else None,
               'total_tokens': total('total_tokens') if complete else None,
               'known_input_tokens': total('known_input_tokens'),
               'known_output_tokens': total('known_output_tokens'),
               'cached_input_tokens': total('cached_input_tokens'),
               'reasoning_output_tokens': total('reasoning_output_tokens'),
               'llm_calls': total('llm_calls'),
               'scope': 'Recorded execution and API usage, not automatic scientific grading. Build and pilot-smoke tokens are excluded.'}
    (root / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    def link(path):
        return quote(os.path.relpath(path, root), safe='/')
    lines = ['# Automated no-policy specialists: question evaluation', '',
             f"{len(rows)} questions; {summary['responses_saved']} saved final responses; "
             f"{status['workers']} concurrent workers.", '',
             'Condition: the existing Base Agent loaded with the corresponding frozen specialty skill '
             'published by the no-policy Agent Builder. Model: `gpt-6-luna`; reasoning: `medium`; '
             'maximum turns: 100 per question. Experience memory is disabled.', '',
             'Each subprocess receives only its exact question, copied supplied inputs mounted '
             'read-only, and the same frozen skill. Manual outputs, other question packages and '
             'pilot-test answers are absent from the Python sandbox. The skill was not rebuilt '
             'or changed after evaluation began.', '',
             '**Execution completion is not a scientific success grade.** Responses can include '
             'qualifications, blocked work or incomplete scientific conclusions. The skill remains '
             'subject to the limitations in its construction decision. No reference answers were supplied or used for grading.', '',
             '| Question | Process outcome | Response | Generated files | Input tokens | Output tokens | Total tokens | Seconds |',
             '| --- | --- | --- | --- | ---: | ---: | ---: | ---: |']
    for row in rows:
        usage = row['usage']
        response = f"[Response]({link(row['response'])})" if row['response'] else 'No final response'
        count = lambda field: f"{usage[field]:,}" if usage.get(field) is not None else 'Unreported'
        seconds = row['elapsed_seconds']
        lines.append(f"| {row['question']} | {row['execution_status']} | {response} | "
                     f"[Files]({link(row['workspace'])}) | {count('input_tokens')} | "
                     f"{count('output_tokens')} | {count('total_tokens')} | {seconds:.1f} |")
    if complete:
        lines += ['', f"Total evaluation usage: **{summary['input_tokens']:,} input + "
                   f"{summary['output_tokens']:,} output = {summary['total_tokens']:,} tokens**, "
                   f"across {summary['llm_calls']} API requests.", '',
                   f"Cached input tokens ({summary['cached_input_tokens']:,}) and reasoning output "
                   f"tokens ({summary['reasoning_output_tokens']:,}) are included in those totals, "
                   'not added again. Token counts come from API usage receipts; repeated history '
                   'is included. The original construction and synthetic pilot-test usage is excluded.']
    else:
        lines += ['', 'Some API usage is unreported; complete totals are deliberately left null. '
                  'Known usage remains available in summary.json.']
    lines += ['', '[Full summary and token receipts](summary.json). Each question folder also '
              'contains its stdout/stderr logs, invocation metadata, result.json, per-call events, '
              'usage.json, copied skill, and native generated files.', '']
    if (root / 'frozen_build/SKILL.md').exists():
        lines += ['[Frozen skill](frozen_build/SKILL.md) · '
                  '[Original construction decision](frozen_build/decision_record.json)', '']
    prior = root / 'existing_cartography.json'
    if prior.exists():
        previous = json.loads(prior.read_text())
        lines += ['The five previously completed Cartography evaluations were preserved: '
                  f"[Cartography results]({link(Path(previous['run_directory']) / 'RESULTS.md')}).", '']
    (root / 'RESULTS.md').write_text('\n'.join(lines))
    print(json.dumps({k: v for k, v in summary.items() if k != 'questions'}, indent=2))
    print('Results index:', root / 'RESULTS.md')


if __name__ == '__main__':
    main()
