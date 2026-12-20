import os, json, csv, sqlite3
from pathlib import Path
import pandas as pd
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
for f in D.iterdir():
 print('\n',f.name)
 if f.suffix=='.csv':
  df=pd.read_csv(f, nrows=5)
  print('first rows columns',df.columns.tolist())
  print(df.to_string(index=False, max_cols=20))
  print('size')
  con=sqlite3.connect(':memory:')
  # count through pandas maybe
  print('line count',sum(1 for _ in open(f, encoding='utf-8'))-1)
 elif f.suffix=='.gpkg':
  c=sqlite3.connect(f)
  print('contents',c.execute('select * from gpkg_contents').fetchall())
  print('geometry cols',c.execute('select * from gpkg_geometry_columns').fetchall())
  print('tables',c.execute("select name from sqlite_master where type='table'").fetchall())
