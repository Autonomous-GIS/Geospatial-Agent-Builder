import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'tiled_roads.py')
s=open(p).read()
old='''    parts, parents = shapely.get_parts(geometries, return_index=True, recursive=True)
    if len(parts) == 0:
        return parts, parents
    keep = np.isin(shapely.get_type_id(parts), [shapely.GeometryType.LINESTRING,
                                                shapely.GeometryType.LINEARRING])
    return parts[keep], parents[keep]
'''
new='''    parts, parents = shapely.get_parts(geometries, return_index=True)
    # get_parts is one level only; recursively expand nested Multi*/GeometryCollection.
    output_parts, output_parents = [], []
    while len(parts):
        type_ids = shapely.get_type_id(parts)
        keep_line = np.isin(type_ids, [shapely.GeometryType.LINESTRING,
                                       shapely.GeometryType.LINEARRING])
        if np.any(keep_line):
            output_parts.append(parts[keep_line])
            output_parents.append(parents[keep_line])
        expand = np.isin(type_ids, [shapely.GeometryType.MULTIPOINT,
                                    shapely.GeometryType.MULTILINESTRING,
                                    shapely.GeometryType.MULTIPOLYGON,
                                    shapely.GeometryType.GEOMETRYCOLLECTION])
        if not np.any(expand):
            break
        child_parts, child_index = shapely.get_parts(parts[expand], return_index=True)
        parent_expand = parents[expand]
        parts, parents = child_parts, parent_expand[child_index]
    if not output_parts:
        return np.empty(0, dtype=object), np.empty(0, dtype=np.int64)
    return np.concatenate(output_parts), np.concatenate(output_parents)
'''
assert old in s
open(p,'w').write(s.replace(old,new))
