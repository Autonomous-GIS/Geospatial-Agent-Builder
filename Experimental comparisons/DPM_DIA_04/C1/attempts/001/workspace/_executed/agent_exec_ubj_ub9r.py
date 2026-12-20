import os,pandas as pd,re
ws=os.environ['AGENT_WORKSPACE']; note=open(ws+'/decision_note.md').read(); df=pd.read_csv(ws+'/results.csv')
print('word count',len(note.split()),'rows',len(df),'columns',len(df.columns),'csv size',os.path.getsize(ws+'/results.csv'))
print(note)
print(df[['LINEARID','FULLNAME','geometry_group','exact_geometry_group_size','findings']].query('exact_geometry_collision').head(6).to_string(index=False))
print('findings counts',df.findings.value_counts().head(12).to_dict())
print('analysis bad zero width?', '\u200b' in open(ws+'/analysis.py').read())