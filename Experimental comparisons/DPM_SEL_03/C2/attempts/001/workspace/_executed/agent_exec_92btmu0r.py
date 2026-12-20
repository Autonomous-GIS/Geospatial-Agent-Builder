from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text().replace('int(((mapped) & (np.bincount(pos, weights=(clipped_length_m > 0), minlength=len(roads)) > 0)).sum())','int((mapped_sel & (clipped_length_m > 0)).sum())')
p.write_text(s)
exec(compile(s,str(p),'exec'),{'__name__':'__main__'})