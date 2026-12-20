from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
s=s.replace("raw_wkb = [x.wkb for x in king.geometry.array]\nraw_counts = Counter(raw_wkb)\nraw_n = np.array([raw_counts[b] for b in raw_wkb], dtype='int64')", "raw_wkb = [x.wkb for x in king.geometry.array]\nraw_hash = [hashlib.sha256(b).hexdigest() for b in raw_wkb]\nraw_counts = Counter(raw_wkb)\nraw_n = np.array([raw_counts[b] for b in raw_wkb], dtype='int64')")
s=s.replace("king['equal_geom_sha256'] = geom_group_key\nking['equal_geom_n'] = geom_group_n\nking['raw_wkb_n'] = raw_n", "king['equal_geom_sha256'] = geom_group_key\nking['equal_geom_n'] = geom_group_n\nking['raw_wkb_sha256'] = raw_hash\nking['raw_wkb_n'] = raw_n")
s=s.replace("'linearid_counties_source', 'equal_geom_sha256',\n              'equal_geom_n', 'raw_wkb_n', 'shared_endpoint_n',", "'linearid_counties_source', 'equal_geom_sha256',\n              'equal_geom_n', 'raw_wkb_sha256', 'raw_wkb_n', 'shared_endpoint_n',")
p.write_text(s)
print('patched')
