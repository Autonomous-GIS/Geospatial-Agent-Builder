from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'; s=p.read_text()
s=s.replace('''    (OUT / "decision_note.md").write_text(note)

    # Hard reconciliation checks after writing.
''','''    if len(note.split()) > 400:
        raise AssertionError(f"decision_note.md exceeds 400 words: {len(note.split())}")
    (OUT / "decision_note.md").write_text(note)

    # Hard reconciliation checks after writing.
''')
s=s.replace('''    if len(check) != n or len(pd.read_csv(HOSPITALS)) != len(raw):
        raise AssertionError("Source/output record reconciliation failed")
''','''    if len(check) != n or len(pd.read_csv(HOSPITALS)) != len(raw):
        raise AssertionError("Source/output record reconciliation failed")
    if check.hospital_id.astype(str).tolist() != rows.hospital_id.astype(str).tolist():
        raise AssertionError("Output record IDs/order do not reconcile to selected source rows")
''')
p.write_text(s)
print('updated')