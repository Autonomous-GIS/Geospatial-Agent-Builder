from pathlib import Path
import os,re
p=Path(os.environ['AGENT_WORKSPACE'])/'brooklyn_park_school_explorer.html'
s=p.read_text()
js=re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>',s,re.S)[-1]
for token in ['const DATA=','function openNeighborhood','function focusFeature','function searchItems','const overviewBounds']:
 print(token, token in js)
print(js[-1500:])
