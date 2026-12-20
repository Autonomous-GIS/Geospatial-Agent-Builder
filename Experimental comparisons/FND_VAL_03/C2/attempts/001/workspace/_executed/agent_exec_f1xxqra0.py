from pathlib import Path
import os
w=Path(os.environ['AGENT_WORKSPACE'])
for f in ['county_service_accounts.csv','statewide_reconciliation.csv']:
 print('\n',f); print((w/f).read_text().splitlines()[:4])
