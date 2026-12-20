from pathlib import Path
import os,pandas as pd,json
W=Path(os.environ['AGENT_WORKSPACE']); D=Path(os.environ['AGENT_DATA_DIR'])
for n in ['pa_monitor_comparison.csv','site_coverage.csv','audit.md','skill_task_state.json']:
 p=W/n; print(n,p.exists(),p.stat().st_size)
print((W/'audit.md').read_text()[:2500])
cc=pd.read_csv(W/'pa_monitor_comparison.csv'); sc=pd.read_csv(W/'site_coverage.csv')
print('comparison shape',cc.shape,'nulls',cc.isna().sum().to_dict())
print(cc.head(3).to_string(index=False))
print('coverage shape',sc.shape,'screen status',sc.screen_supported.value_counts().to_dict(),'nulls key',sc[['site_id','poc','sample_duration','screen_reason']].isna().sum().to_dict())
