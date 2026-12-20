import os,pathlib,subprocess,pandas as pd,json
from PIL import Image
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
# inspect expected artifacts and note size/word limit, CSV consistency
for name in ['map_a.png','map_b.png','map_data.csv','decision_note.md','analysis.py']:
 p=ws/name; assert p.is_file() and p.stat().st_size>0, name
note=(ws/'decision_note.md').read_text(); print('note_words',len(note.split()))
for f in ['map_a.png','map_b.png']:
 im=Image.open(ws/f); im.verify(); print(f,Image.open(ws/f).size)
df=pd.read_csv(ws/'map_data.csv',dtype={'GEOID':str})
print('CSV rows',len(df),'unique GEOID',df.GEOID.nunique(),'available',df.poverty_rate_pct.notna().sum(),'missing',df.poverty_rate_pct.isna().sum())
print('missing row',df.loc[df.poverty_rate_pct.isna(),['GEOID','poverty_universe_est','below_poverty_est','estimate_status']].to_dict('records'))
assert len(df)==495 and df.GEOID.nunique()==495 and df.poverty_rate_pct.notna().sum()==494
assert df.loc[df.poverty_rate_pct.isna(),'GEOID'].iloc[0]=='53033990100'
# compare saved outputs after rerun for reproducibility
before={x:(ws/x).stat().st_size for x in ['map_a.png','map_b.png','map_data.csv']}
r=subprocess.run(['python',str(ws/'analysis.py')],cwd=ws,capture_output=True,text=True)
print('rerun_exit',r.returncode,'diagnostics',r.stdout[:650].replace('\n',' | '))
print('stable sizes',{x:(before[x],(ws/x).stat().st_size) for x in before})
print('state gates',json.loads((ws/'skill_task_state.json').read_text())['validation_gates'])