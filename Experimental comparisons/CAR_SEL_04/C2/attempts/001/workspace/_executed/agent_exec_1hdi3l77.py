import os,pathlib,subprocess,pandas as pd,csv
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); r=subprocess.run(['python',str(w/'analysis.py')],text=True,capture_output=True,timeout=180)
print('exit',r.returncode,'stdout',r.stdout.strip(),'stderr',r.stderr[-500:])
print(pd.read_csv(w/'map_data.csv').to_string(index=False));print('wordcount',len((w/'decision_note.md').read_text().split()))
from PIL import Image
im=Image.open(w/'map.png'); im.verify(); im=Image.open(w/'map.png');print('png',im.format,im.size,(w/'map.png').stat().st_size)
print('script asserts new counts', '315' in (w/'analysis.py').read_text())