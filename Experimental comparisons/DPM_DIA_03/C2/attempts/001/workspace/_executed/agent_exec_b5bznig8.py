from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
s=s.replace("'colorinterp':ds.colorinterp}", "'colorinterp':ds.colorinterp,'gcp_count':len(ds.gcps[0]),'rpcs_present':ds.rpcs is not None}")
s=s.replace("f\"descriptions={info['descriptions']}; mask_flags={info['mask_flags']}; colorinterp={info['colorinterp']}; tags={info['tags']}\")", "f\"descriptions={info['descriptions']}; mask_flags={info['mask_flags']}; colorinterp={info['colorinterp']}; \"\n            f\"GCP_count={info['gcp_count']}; RPC_present={info['rpcs_present']}; tags={info['tags']}\")")
p.write_text(s)
print('updated')
