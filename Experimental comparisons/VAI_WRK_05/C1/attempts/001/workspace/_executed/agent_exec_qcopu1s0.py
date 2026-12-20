import os,pathlib,json,pandas as pd
w=pathlib.Path(os.environ['AGENT_WORKSPACE']);q=json.load(open(w/'qa_summary.json'));print('road counts',q['road_rows_source'],q['duplicate_geometries_removed'],q['road_rows_after_geometry_dedup']);print(q['roads']);print(pd.read_csv(w/'results.csv').to_string(index=False))
