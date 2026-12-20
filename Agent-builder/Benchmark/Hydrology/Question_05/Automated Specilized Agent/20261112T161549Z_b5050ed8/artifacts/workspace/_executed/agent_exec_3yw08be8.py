import pandas as pd, os
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
for f in D.glob('*.csv'):
    df=pd.read_csv(f)
    print('\nFILE',f.name, 'shape',df.shape,'columns',list(df.columns))
    print(df.head(6).to_string(index=False))
    print(df.tail(3).to_string(index=False))
