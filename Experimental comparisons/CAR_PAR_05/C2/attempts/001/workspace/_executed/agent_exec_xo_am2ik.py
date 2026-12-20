from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
s=s.replace('result.append(f"{lower*100:.2f}%–≤{upper*100:.2f}%")\n        lower = float(upper)', 'result.append((f"≤{upper*100:.2f}%" if not result else\n                       f">{lower*100:.2f}% to ≤{upper*100:.2f}%"))\n        lower = float(upper)')
p.write_text(s)
print('patched explicit interval semantics')