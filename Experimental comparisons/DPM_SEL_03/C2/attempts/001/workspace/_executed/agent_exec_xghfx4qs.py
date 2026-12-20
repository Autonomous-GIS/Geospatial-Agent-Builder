from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'; s=p.read_text().replace('saved = pd.read_csv(result_path)','saved = pd.read_csv(result_path, dtype={"county_geoid": "string"})'); p.write_text(s)
exec(compile(s,str(p),'exec'),{'__name__':'__main__'})