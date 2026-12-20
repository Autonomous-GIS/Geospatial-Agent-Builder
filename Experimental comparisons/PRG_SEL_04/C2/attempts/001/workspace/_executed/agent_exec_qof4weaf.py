import os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
s=s.replace('''    total = int(counts.sum())
    rows = [
''','''    total = int(counts.sum())
    # With no valid included cells there is no class row to enumerate. Emit an
    # explicit empty-scope record (blank class/percentage, N=0) rather than
    # silently dropping the selected county or claiming a 0% share.
    if total == 0:
        rows = [{"class_code": "", "count": 0, "percent": None,
                 "valid_cell_total": 0}]
    else:
        rows = [
''')
s=s.replace('''        for code, count in zip(codes, counts)
    ]
    if total and''','''            for code, count in zip(codes, counts)
        ]
    if total and''')
p.write_text(s)
print(s[s.index('    total = int(counts.sum())'):s.index('    if total and')])