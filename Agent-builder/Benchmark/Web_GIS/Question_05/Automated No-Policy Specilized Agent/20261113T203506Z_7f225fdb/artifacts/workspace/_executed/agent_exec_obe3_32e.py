import os,pathlib,json,zipfile
W=pathlib.Path(os.environ['AGENT_WORKSPACE'])
s=(W/'index.html').read_text()
for line in s.splitlines():
 if 'highlightNeighborhood' in line or 'function update' in line or 'byId' in line and 'allView' in line: print(line[:1500])
print('zip names',zipfile.ZipFile(W/'nyc_explorer_bundle.zip').namelist())
print('QA',json.loads((W/'qa_report.json').read_text())['checks'])