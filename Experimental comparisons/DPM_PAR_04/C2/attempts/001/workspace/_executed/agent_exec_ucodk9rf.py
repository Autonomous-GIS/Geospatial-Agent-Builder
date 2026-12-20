import os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
s=s.replace('''    same_key_ids = (int(ids_per_key[primary_key]) if pd.notna(primary_key) else pd.NA)
    split = int(keys_per_id[site_id]) > 1
    shared = pd.notna(same_key_ids) and int(same_key_ids) > 1
''','''    per_key_ids = {key: int(ids_per_key[key]) for key in keys}
    split = int(keys_per_id[site_id]) > 1
    shared = any(count > 1 for count in per_key_ids.values())
''')
s=s.replace('''        "recorded_site_id_count_at_coordinate_key": same_key_ids,
''','''        "recorded_site_id_count_by_coordinate_key": ";".join(
            f"{key}:{per_key_ids[key]}" for key in keys),
''')
p.write_text(s)
