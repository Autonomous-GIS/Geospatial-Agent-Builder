import os,subprocess,sys
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE'])
p=W/'decision_note.md'; note=p.read_text()
note=note.replace('OPEN status and county assignment use the supplied hospital CSV\'s status and county FIPS. Road lines were intersected', 'OPEN status and county assignment use the supplied hospital CSV\'s status and county FIPS. Counts include every OPEN row regardless of listed facility type; the inventory spans acute, psychiatric, rehabilitation, long-term-care, military, and other types, so these are not acute-care-only counts. Road lines were intersected')
p.write_text(note)
p=W/'analysis.py'; s=p.read_text().replace('# OPEN hospitals: preserve the provided FIPS/county assignment. Do not infer\n# capacity for missing beds; observed bed sums are partial known totals.', '# OPEN hospital records: include every listed type, preserving provided FIPS/county\n# assignment. Do not infer capacity for missing beds; known bed sums are partial.')
s=s.replace('# Roads: query spatial candidates then intersect with each polygon. This avoids', '# All supplied road line types are included (no road-class filtering). Query spatial\n# candidates then intersect with each polygon. This avoids')
p.write_text(s)
q=subprocess.run([sys.executable,str(p)],capture_output=True,text=True)
print('run',q.returncode,q.stdout.splitlines()[:3],q.stderr)
print('note words',len(note.split()))
