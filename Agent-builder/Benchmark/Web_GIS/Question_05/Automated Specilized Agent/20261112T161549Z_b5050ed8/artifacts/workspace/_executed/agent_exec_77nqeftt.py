from pathlib import Path
import os,re
W=Path(os.environ['AGENT_WORKSPACE']);src=re.search(r'<script>(.*?)</script>',(W/'index.html').read_text(),re.S).group(1)
pos=src.index('async function load()')
print(src[pos:pos+1300])