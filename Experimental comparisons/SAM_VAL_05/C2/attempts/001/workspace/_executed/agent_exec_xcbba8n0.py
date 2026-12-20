import os,pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'; s=p.read_text()
s=s.replace("        valid_codes = np.isin(arr, list(VALID))", "        valid_codes = (arr != src.nodata) if src.nodata is not None else (arr != 0)")
s=s.replace("                islands=sum(v == 0 for v in w.cardinalities.values()),\n                edges=int(sum(w.cardinalities.values()) / 2))", "                islands=sum(v == 0 for v in w.cardinalities.values()),\n                neighbor_links=int(sum(w.cardinalities.values())),\n                undirected_pairs=len({tuple(sorted((i, j))) for i, js in w.neighbors.items() for j in js}))")
s=s.replace("'perm_q975','islands','edges']", "'perm_q975','islands','neighbor_links','undirected_pairs']")
p.write_text(s)
