from pathlib import Path
import os, runpy
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
s=s.replace("loc='lower left', frameon=True, fontsize=7.5, title_fontsize=8", "loc='upper left', bbox_to_anchor=(0.015,0.985), frameon=True, fontsize=7.5, title_fontsize=8",1)
s=s.replace("loc='lower right', frameon=True, fontsize=7.5, title_fontsize=8", "loc='upper right', bbox_to_anchor=(0.985,0.985), frameon=True, fontsize=7.5, title_fontsize=8",1)
s=s.replace("xytext=(8, 9), textcoords='offset points'", "xytext=(12, 14), textcoords='offset points'")
p.write_text(s)
runpy.run_path(str(p),run_name='__main__')