from pathlib import Path
import os
s=(Path(os.environ['AGENT_WORKSPACE'])/'_harness_tmp.js').read_text()
for key in ['await load();','window.addEventListener(\'resize\',resize);load();','const names=']:
 print(key, s.find(key))
print(s[s.find('async function load()'):s.find('async function load()')+1200])