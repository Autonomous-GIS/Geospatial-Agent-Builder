import os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'build_brooklyn_facilities.py'
s=p.read_text()
s=s.replace("def value_counts(s):\n    return {str(k):int(v) for k,v in s.value_counts(dropna=False).items()}\n", "def value_counts(s):\n    return {str(k):int(v) for k,v in s.value_counts(dropna=False).items()}\n\ndef series_exact(a,b):\n    if pd.api.types.is_numeric_dtype(a.dtype) and pd.api.types.is_numeric_dtype(b.dtype):\n        av=pd.to_numeric(a,errors='coerce').to_numpy(dtype='float64')\n        bv=pd.to_numeric(b,errors='coerce').to_numpy(dtype='float64')\n        return bool(np.array_equal(av,bv,equal_nan=True))\n    av=a.astype('string').fillna('<NULL>').reset_index(drop=True)\n    bv=b.astype('string').fillna('<NULL>').reset_index(drop=True)\n    return bool(av.equals(bv))\n")
old="""if not fac_rb.geometry.dropna().geom_type.eq('Point').all():
    raise ValueError('Non-point geometry found in facility layer.')
os.replace(stage,GPKG)"""
new="""if not fac_rb.geometry.dropna().geom_type.eq('Point').all():
    raise ValueError('Non-point geometry found in facility layer.')
# Compare the reopened product to the pre-write objects keyed by their record IDs.
fa=fac.set_index('uid').sort_index(); fb=fac_rb.set_index('uid').sort_index()
facility_attrs_exact=all(series_exact(fa[c],fb[c]) for c in fa.columns if c!='geometry')
facility_geom_exact=all((ga is None and gb is None) or (ga is not None and gb is not None and ga.equals_exact(gb,0))
                        for ga,gb in zip(fa.geometry,fb.geometry))
na=nta_export.set_index('source_fid').sort_index(); nb=nta_rb.set_index('source_fid').sort_index()
nta_attrs_exact=(na.index.equals(nb.index) and all(series_exact(na[c],nb[c]) for c in na.columns if c!='geometry'))
nta_geom_exact=(na.index.equals(nb.index) and all(ga.equals_exact(gb,0) for ga,gb in zip(na.geometry,nb.geometry)))
readback_checks={'facility_source_attribute_values_exact':bool(facility_attrs_exact),
                 'facility_geometry_values_exact':bool(facility_geom_exact),
                 'nta_source_attributes_exact_by_source_fid':bool(nta_attrs_exact),
                 'nta_geometry_exact_by_source_fid':bool(nta_geom_exact)}
if not all(readback_checks.values()):
    raise ValueError(f'GeoPackage read-back semantic comparison failed: {readback_checks}')
os.replace(stage,GPKG)"""
if old not in s: raise SystemExit('readback anchor not found')
s=s.replace(old,new)
s=s.replace("'facility_output_schema_fields':fac_rb.columns.tolist(),'nta_output_count_matches_input':bool(len(nta_rb)==len(nta_src))}", "'facility_output_schema_fields':fac_rb.columns.tolist(),'nta_output_count_matches_input':bool(len(nta_rb)==len(nta_src)),**readback_checks}")
s=s.replace("- GeoPackage was reopened from disk and row counts, UID integrity, geometry counts/types, and per-layer CRS checked.", "- GeoPackage was reopened from disk and row counts, UID integrity, all retained facility attributes and geometries, source NTA attributes/geometries keyed by source_fid, geometry counts/types, and per-layer CRS checked.")
p.write_text(s)
print('readback semantic check inserted', 'facility_source_attribute_values_exact' in s)
