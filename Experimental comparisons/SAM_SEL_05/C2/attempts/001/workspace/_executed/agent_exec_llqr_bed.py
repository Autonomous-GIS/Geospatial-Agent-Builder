import os,pathlib,pandas as pd
W=pathlib.Path(os.environ['AGENT_WORKSPACE']); r=pd.read_csv(W/'results.csv')
print(r.groupby('radius_m').agg(r=('pearson_r_across_4_sites','first'),rc=('pearson_r_common_days_across_4_sites','first'),min_share=('developed_share','min'),max_share=('developed_share','max'),valid_min=('valid_landcover_cells','min'),valid_max=('valid_landcover_cells','max')).to_string())
print(r[r.radius_m==1000][['site_num','developed_share','pm25_mean_ug_m3','valid_landcover_cells','landcover_nodata_cells_in_circle']].to_string(index=False))
print('grid cells per 500',r[r.radius_m==500][['site_num','valid_landcover_cells']].to_dict('records'))