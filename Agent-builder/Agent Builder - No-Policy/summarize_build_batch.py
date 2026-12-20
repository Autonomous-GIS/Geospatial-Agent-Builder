#!/usr/bin/env python3
"""Index a completed role-only build batch and its API usage receipts."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
from urllib.parse import quote


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-dir', type=Path, required=True)
    args = parser.parse_args()
    root = args.run_dir.resolve()
    state = json.loads((root / 'status.json').read_text())
    if state['phase'] not in {'finished', 'interrupted'}:
        parser.error('Wait for the batch to finish before building the final index')
    rows = []
    for slug, job in state['jobs'].items():
        directory = Path(job['job_directory'])
        def load(name):
            path = directory / name
            return json.loads(path.read_text()) if path.is_file() else {}
        usage = load('usage.json')
        verification = load('verification.json')
        rows.append({'slug': slug, 'specialty': job['specialty'], 'request': job['request'],
                     'status': job['status'], 'job_directory': str(directory),
                     'release_directory': str(directory / 'release'),
                     'skill': str(directory / 'release/SKILL.md') if (directory / 'release/SKILL.md').is_file() else None,
                     'decision_record': str(directory / 'release/decision_record.json'),
                     'mode': verification.get('mode'), 'provisional': verification.get('provisional'),
                     'accepted_sources': verification.get('accepted_sources'),
                     'verification': verification, 'usage': usage,
                     'elapsed_seconds': job.get('elapsed_seconds'), 'error': load('build_result.json').get('error')})
    complete = all(r['usage'].get('usage_complete', False) for r in rows)
    def total(field):
        return sum(r['usage'].get(field, 0) or 0 for r in rows)
    summary = {'batch_directory': str(root), 'workers': state['workers'], 'agents_requested': len(rows),
               'counts': dict(Counter(r['status'] for r in rows)),
               'skill_releases': sum(r['status'] == 'published' and r['mode'] == 'skill' for r in rows),
               'base_only_releases': sum(r['status'] == 'published' and r['mode'] == 'base_only' for r in rows),
               'provisional_releases': sum(bool(r['provisional']) for r in rows if r['status'] == 'published'),
               'usage_complete': complete, 'input_tokens': total('input_tokens') if complete else None,
               'output_tokens': total('output_tokens') if complete else None,
               'total_tokens': total('total_tokens') if complete else None,
               'known_input_tokens': total('known_input_tokens'), 'known_output_tokens': total('known_output_tokens'),
               'cached_input_tokens': total('cached_input_tokens'),
               'reasoning_output_tokens': total('reasoning_output_tokens'), 'llm_calls': total('llm_calls'),
               'builds': rows, 'condition': 'automated_no_policy_specialist', 'scope': 'Construction and loading checks only; no held-out benchmark questions were run.'}
    (root / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    def link(path):
        return quote(os.path.relpath(path, root), safe='/')
    lines = ['# Ten-specialist no-policy Agent Builder batch', '',
             f"{len(rows)} requested builds; {summary['counts'].get('published', 0)} published releases; "
             f"{state['workers']} concurrent build workers.", '',
             'Model: `gpt-6-luna`; reasoning effort: `medium`; maximum construction steps: 100. '
             'Builder: independent no-policy baseline, without the empirical policy catalog or curated GIScience foundation. '
             'Each builder received only its canonical one-sentence specialty request. '
             'Questions, source datasets, manual answers and automated evaluation results were withheld.', '',
             'Every published release was checked against its request, native review result and '
             'skill checksum. Specialist skills were loaded through the Base Agent’s skill loader '
             'without making additional model calls. A base-only allocation is retained as a '
             'documented policy decision rather than manufacturing a placeholder skill.', '',
             '**Publication and loading checks are not scientific performance validation.** '
             'Provisional flags and limitations remain in each decision record.', '',
             '| Specialty | Build status | Release | Provisional | Input tokens | Output tokens | Total tokens | Seconds |',
             '| --- | --- | --- | --- | ---: | ---: | ---: | ---: |']
    for row in rows:
        usage = row['usage']
        count = lambda field: f"{usage[field]:,}" if usage.get(field) is not None else 'Unreported'
        release = f"[SKILL.md]({link(row['skill'])})" if row['skill'] else ('Base only' if row['mode'] == 'base_only' else 'Not published')
        seconds = row['elapsed_seconds']
        timing = f'{seconds:.1f}' if seconds is not None else '—'
        lines.append(f"| {row['specialty']} | {row['status']} | {release} | {row['provisional']} | "
                     f"{count('input_tokens')} | {count('output_tokens')} | {count('total_tokens')} | {timing} |")
    if complete:
        lines += ['', f"Total construction usage: **{summary['input_tokens']:,} input + "
                  f"{summary['output_tokens']:,} output = {summary['total_tokens']:,} tokens**, "
                  f"across {summary['llm_calls']} API calls.", '',
                  'Cached input and reasoning output are subsets of those counts, not extra tokens. '
                  'The existing Cartography build and its evaluations are excluded from this batch usage.']
    else:
        lines += ['', 'Complete usage is unavailable for at least one build; totals remain null. '
                  'Known API-reported usage is retained in summary.json.']
    cart = root / 'existing_cartography.json'
    if cart.is_file():
        record = json.loads(cart.read_text())
        original = Path(record['existing_cartography_release'])
        lines += ['', '## Existing Cartography specialist', '',
                  'The previously built Cartography release was preserved and excluded from the queue: '
                  f"[SKILL.md]({link(original / 'SKILL.md')}) · "
                  f"[decision record]({link(original / 'decision_record.json')})."]
    lines += ['', 'Per-agent folders retain `request.txt`, `release/`, `research/`, '
              '`events.jsonl`, `usage.json`, `build_result.json`, `verification.json` and '
              '`status.json`. The batch `logs/` folder retains stdout/stderr and invocations.', '',
              '[Full build and token summary](summary.json). Generated releases remain local.', '']
    (root / 'RESULTS.md').write_text('\n'.join(lines))
    print(json.dumps({k: v for k, v in summary.items() if k != 'builds'}, indent=2))
    print('Build index:', root / 'RESULTS.md')


if __name__ == '__main__':
    main()
