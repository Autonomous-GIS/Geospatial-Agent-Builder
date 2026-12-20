"""Verify complete review coverage and preservation of supplied inputs."""
from pathlib import Path
import hashlib
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent


def main():
    reviewed = json.loads((HERE / 'question_review.json').read_text())['questions']
    profiles = json.loads((HERE / 'input_profiles.json').read_text())
    files = sorted(ROOT.glob('*/Question_*/question.txt'))
    assert len(files) == len(reviewed) == 50
    keys = [q['question'] for q in reviewed]
    assert len(set(keys)) == 50
    assert set(keys) == {str(p.parent.relative_to(ROOT)) for p in files}
    groups = {}
    input_count = 0
    for row in reviewed:
        key = row['question']
        groups.setdefault(key.split('/')[0], []).append(row['status'])
        text = (ROOT / key / 'question.txt').read_text().strip()
        assert text == row['current_question'], key
        assert row['status'] in {'retained', 'revised'}
        assert (text == row['original_question']) == (row['status'] == 'retained'), key
        inputs = ROOT / key / 'inputs'
        actual_files = {p.name for p in inputs.rglob('*') if p.is_file()}
        assert actual_files == set(row['inputs']), key
        for name, expected_hash in row['inputs'].items():
            assert hashlib.sha256((inputs / name).read_bytes()).hexdigest() == expected_hash, (key, name)
            input_count += 1
    assert len(groups) == 10 and all(len(g) == 5 for g in groups.values())
    assert all('error' not in p for p in profiles['profiles'].values())
    result = {
        'questions_reviewed': 50, 'agents': 10, 'questions_per_agent': 5,
        'questions_revised': sum(q['status'] == 'revised' for q in reviewed),
        'questions_retained': sum(q['status'] == 'retained' for q in reviewed),
        'input_files_checked_unchanged': input_count,
        'unique_input_contents_readable': len(profiles['profiles']),
        'question_texts_match_review_record': True,
        'scope': 'Input integrity and review completeness only; not benchmark solutions or live agent execution.'}
    (HERE / 'verification.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
