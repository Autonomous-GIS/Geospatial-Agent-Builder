import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py'); s=open(p).read()
needle='''add(audit, "polygon_candidate_records", len(candidates), "features", "source line geometry intersects supplied King polygon")\n'''
rep=needle+'''add(audit, "polygon_candidates_exact_source_geometry_duplicate_groups", int((source_hash_counts > 1).sum()), "groups", "normalized projected source geometry equality, direction-insensitive")\nadd(audit, "polygon_candidates_exact_source_geometry_duplicate_records", int(source_hash_counts[source_hash_counts > 1].sum()), "features", "all candidate members of exact source geometry duplicate groups")\n'''
assert needle in s; open(p,'w').write(s.replace(needle,rep))