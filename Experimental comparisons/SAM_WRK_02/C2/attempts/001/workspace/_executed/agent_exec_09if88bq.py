from pathlib import Path
import os,json,pandas as pd
W=Path(os.environ['AGENT_WORKSPACE'])
p=W/'skill_task_state.json'; st=json.loads(p.read_text()); print('completed',st.get('completed_operations')); print('selected method',st.get('selected_method')); print('validation',st.get('validation_gates')); print('CSV header/rows',pd.read_csv(W/'king_terrain_cover.csv').columns.tolist(),len(pd.read_csv(W/'king_terrain_cover.csv'))); print('docs bytes', (W/'methods.md').stat().st_size,(W/'geographic_summary.md').stat().st_size)
