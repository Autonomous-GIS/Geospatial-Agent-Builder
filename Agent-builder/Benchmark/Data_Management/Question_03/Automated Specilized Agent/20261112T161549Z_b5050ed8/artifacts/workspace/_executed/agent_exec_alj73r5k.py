import os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'build_brooklyn_facilities.py'
s=p.read_text()
s=s.replace("CODE_FIELDS = ['zipcode'", "CODE_FIELDS = ['zipcode'")
s=s.replace("TEXT_FIELDS = ['uid','facname','streetname','address'", "TEXT_FIELDS = ['uid','facname','addressnum','streetname','address'")
s=s.replace("for c in ['addressnum','latitude','longitude','capacity']:", "for c in ['latitude','longitude','capacity']:")
s=s.replace("for c in ['addressnum','latitude','longitude','capacity','xcoord','ycoord']:", "for c in ['latitude','longitude','capacity','xcoord','ycoord']:")
s=s.replace("'addressnum':'Address number; numeric field, nulls retained.'", "'addressnum':'Address number/range as supplied (includes mixed numeric and alphanumeric values); stored as text.'")
p.write_text(s)
print('patched', 'addressnum' in s)
