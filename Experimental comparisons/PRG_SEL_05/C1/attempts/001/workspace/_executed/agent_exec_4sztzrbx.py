p='/tmp/gis_run_skg0inkp/workspace/analysis.py'
s=open(p).read(); s=s.replace('    ties = joined.groupby("_origin_row", sort=False)["_origin_row"].transform("size")\n    chosen = joined.drop_duplicates("_origin_row", keep="first").copy()\n    chosen["nearest_tie_count"] = ties.loc[chosen.index].astype(int)\n', '    joined["nearest_tie_count"] = joined.groupby("_origin_row", sort=False)["_origin_row"].transform("size").astype(int)\n    chosen = joined.drop_duplicates("_origin_row", keep="first").copy()\n')
open(p,'w').write(s)
