import os,re
from pathlib import Path
h=(Path(os.environ['AGENT_WORKSPACE'])/'corrected_local_explorer.html').read_text()
s=re.search(r'<script>(.*?)</script>',h,re.S).group(1)
print(repr(s[:200])); i=s.find('features.forEach');print(repr(s[i-40:i+60]))