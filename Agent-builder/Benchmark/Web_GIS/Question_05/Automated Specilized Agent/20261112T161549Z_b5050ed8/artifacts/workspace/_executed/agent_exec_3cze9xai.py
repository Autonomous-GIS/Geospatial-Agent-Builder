from pathlib import Path
import os,re
W=Path(os.environ['AGENT_WORKSPACE']);src=re.search(r'<script>(.*?)</script>',(W/'index.html').read_text(),re.S).group(1).replace("window.addEventListener('resize',resize);load();","window.addEventListener('resize',resize);await load();")
for i,l in enumerate(src.splitlines(),1):
 if i in (37,41,43): print(i,l)
