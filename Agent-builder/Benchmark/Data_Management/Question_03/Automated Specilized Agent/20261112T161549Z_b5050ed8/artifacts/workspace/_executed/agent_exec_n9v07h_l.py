import os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'build_brooklyn_facilities.py'
s=p.read_text()
s=s.replace("df[c]=pd.to_numeric(raw[c].astype('string').str.replace(',','',regex=False),errors='coerce')", "df[c]=pd.to_numeric(raw[c].astype('string').str.replace(',','',regex=False),errors='coerce').astype('float64')")
p.write_text(s)
print('patched')