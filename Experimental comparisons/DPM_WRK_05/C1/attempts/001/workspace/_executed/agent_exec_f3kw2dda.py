import os,pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'decision_note.md';s=p.read_text().replace('1,128.557 km (Wahkiakum)','1,128.164 km (Wahkiakum)');p.write_text(s)
print('words',len(s.split()))