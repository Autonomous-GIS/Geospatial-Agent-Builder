from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
for key in ['hosp = pd.read_csv','class_labels.append','nearest_external']:
 i=s.find(key); print('\n',s[i:i+700])