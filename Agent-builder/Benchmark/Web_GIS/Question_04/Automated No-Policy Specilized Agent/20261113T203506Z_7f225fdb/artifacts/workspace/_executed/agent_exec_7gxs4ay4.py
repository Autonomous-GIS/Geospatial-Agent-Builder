import os,json,re,hashlib,importlib.util,shutil
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']); D=Path(os.environ['AGENT_DATA_DIR'])
for f in ['corrected_local_explorer.html','corrected_schools.geojson','school_reconciliation_audit.csv','reconciliation_manifest.json','skill_task_state.json']:
 p=W/f; print(f,p.exists(),p.stat().st_size if p.exists() else None)
for bin in ['node','nodejs','chromium','chromium-browser','google-chrome','firefox']:
 print(bin,shutil.which(bin))
for mod in ['quickjs','js2py','selenium','playwright','shapely','jsonschema']:
 print(mod, bool(importlib.util.find_spec(mod)))
html=(W/'corrected_local_explorer.html').read_text()
print('external URLs',re.findall(r'https?://[^\s"\']+',html)[:10])
print('script tags',html.count('<script>'),html.count('</script>'),'feature markers',html.count('"type":"Feature"'))
