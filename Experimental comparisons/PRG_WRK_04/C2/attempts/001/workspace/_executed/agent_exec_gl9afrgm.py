import os,sys,subprocess,hashlib,csv,math
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
files=['results.csv','decision_note.md','analysis.py']
for fn in files:
 p=w/fn
 print(fn,'exists',p.is_file(),'bytes',p.stat().st_size if p.exists() else None)
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
before=sha(w/'results.csv')
r=subprocess.run([sys.executable,str(w/'analysis.py'),'--data-dir',str(d),'--output-dir',str(w)],capture_output=True,text=True)
print('rerun_exit',r.returncode,'csv_byte_identical',before==sha(w/'results.csv'))
print('stdout',r.stdout.strip().replace('\n',' | '))
rows=list(csv.DictReader((w/'results.csv').open()))
print('header',list(rows[0]),'nrows',len(rows))
for county in sorted(set(row['county'] for row in rows)):
 rr=[row for row in rows if row['county']==county]
 print(county,'class_rows',len(rr),'counts',sum(int(x['pixel_count']) for x in rr),'share_total',sum(float(x['share']) for x in rr),'valid_numeric',all(0 <= float(x['share']) <= 1 for x in rr))
print('note_words',len((w/'decision_note.md').read_text().split()))
print('analysis_compile',subprocess.run([sys.executable,'-m','py_compile',str(w/'analysis.py')],capture_output=True,text=True).returncode)