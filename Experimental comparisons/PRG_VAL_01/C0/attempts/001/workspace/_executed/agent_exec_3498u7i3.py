import os
w=os.environ['AGENT_WORKSPACE']; p=os.path.join(w,'test_pa_tract_acs.py'); s=open(p).read()
s=s.replace('def _find_inputs():\n', 'def _union_area(geometries):\n    """Return union area across GeoPandas/Shapely versions."""\n    union = geometries.union_all() if hasattr(geometries, "union_all") else geometries.unary_union\n    return float(union.area)\n\n\ndef _find_inputs():\n')
s=s.replace('union_area = float(projected.geometry.unary_union.area)', 'union_area = _union_area(projected.geometry)')
s=s.replace('float(projected.geometry.unary_union.area)', '_union_area(projected.geometry)')
open(p,'w').write(s)
