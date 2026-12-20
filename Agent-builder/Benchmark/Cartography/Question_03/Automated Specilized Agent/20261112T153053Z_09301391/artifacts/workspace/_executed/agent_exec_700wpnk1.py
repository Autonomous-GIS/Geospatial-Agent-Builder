import os, subprocess, json
ws=os.environ['AGENT_WORKSPACE']; pdf=os.path.join(ws,'brooklyn_older_adults_park_property_brief.pdf')
r=subprocess.run(['pdfinfo',pdf],capture_output=True,text=True,check=True)
print('\n'.join(x for x in r.stdout.splitlines() if x.startswith(('Pages:','Page size:','File size:'))))
text=subprocess.run(['pdftotext',pdf,'-'],capture_output=True,text=True,check=True).stdout
print('required phrases', {q:(q in text) for q in ['14 are','not service reach','No estimate','SOURCE IDS (as listed in supplied metadata)']})
print('page breaks',text.count('\f'))
