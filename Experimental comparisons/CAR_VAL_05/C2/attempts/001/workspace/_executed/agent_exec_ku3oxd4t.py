from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
s=s.replace('s=58, c=color','s=42, c=color')
start=s.index('# Scale bar (projected metres)')
end=s.index('fig.text(0.06, 0.035,', start)
s=s[:start]+s[end:]
p.write_text(s)
print('downsized symbols, removed colliding scale bar')