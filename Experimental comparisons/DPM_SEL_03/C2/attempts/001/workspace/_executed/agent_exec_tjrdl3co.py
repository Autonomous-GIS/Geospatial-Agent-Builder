from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'; s=p.read_text().replace('float_format="%.3f"','float_format="%.6f"'); p.write_text(s)
exec(compile(s,str(p),'exec'),{'__name__':'__main__'})
