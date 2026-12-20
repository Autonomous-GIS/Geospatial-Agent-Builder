from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
exec(compile(p.read_text(),str(p),'exec'),{'__name__':'__main__'})