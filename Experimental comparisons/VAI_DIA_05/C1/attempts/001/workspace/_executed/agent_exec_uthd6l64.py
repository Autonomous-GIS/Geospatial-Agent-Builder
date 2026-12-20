from pathlib import Path
import os, subprocess
ws=Path(os.environ['AGENT_WORKSPACE']); p=ws/'analysis.py'; s=p.read_text()
s=s.replace('Monthly differences range from {monthly_diffs.min():.2f} to {monthly_diffs.max():.2f} µg/m³ (Broward minus Miami-Dade; monthly detail in results.csv).', 'Monthly differences range from {monthly_diffs.min():.2f} to {monthly_diffs.max():.2f} µg/m³ (Broward minus Miami-Dade), with a slight monthly reversal; see results.csv.')
p.write_text(s)
r=subprocess.run(['python',str(p)],capture_output=True,text=True)
print('exit',r.returncode,r.stdout,r.stderr[:2000])
print('words',len((ws/'decision_note.md').read_text().split()))
