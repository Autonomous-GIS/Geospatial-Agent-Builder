from pathlib import Path
import os
try:
 import fitz
 d=fitz.open(Path(os.getenv('AGENT_WORKSPACE'))/'brooklyn_age65_share_briefing.pdf')
 txt='\n'.join(pg.get_text() for pg in d)
 print(txt[-1200:])
except Exception as e: print(type(e).__name__,e)
