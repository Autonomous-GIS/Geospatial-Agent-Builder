import os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'build_brooklyn_facilities.py'
s=p.read_text()
s=s.replace("nta_src=gpd.read_file(NTA_SRC,layer='nta_brooklyn')", "nta_src=gpd.read_file(NTA_SRC,layer='nta_brooklyn',fid_as_index=True)\nnta_src=nta_src.rename_axis('source_fid').reset_index()")
s=s.replace("# Preserve supplied polygon attributes; source primary key is regenerated internally.\nnta_export=nta_src.copy().drop(columns=['fid'],errors='ignore')", "# Preserve source polygon attributes and original package row key as source_fid;\n# GeoPackage creates a new internal primary key for the output layer.\nnta_export=nta_src.copy()")
s=s.replace("for c in nta_src.columns:\n    if c=='geometry': typ='MULTIPOLYGON'; desc='Source NTA boundary geometry retained in source CRS EPSG:4326.'\n    else:\n        typ=str(nta_src[c].dtype).upper(); desc='Source polygon attribute retained as supplied; no source data dictionary accompanied the file.'", "for c in nta_src.columns:\n    if c=='geometry': typ='MULTIPOLYGON'; desc='Source NTA boundary geometry retained in source CRS EPSG:4326.'\n    elif c=='source_fid': typ='INTEGER'; desc='Original input GeoPackage feature row key copied as source_fid; technical row identifier, not asserted as real-world identity.'\n    else:\n        typ=str(nta_src[c].dtype).upper(); desc='Source polygon attribute retained as supplied; no source data dictionary accompanied the file.'")
s=s.replace("The NTA layer contains 69 supplied polygon features.", "The NTA layer contains 69 supplied polygon features; the input GeoPackage row key is retained as `source_fid` (the output GeoPackage also has its own internal FID).")
p.write_text(s)
print('patched source fid', "fid_as_index=True" in s, "source_fid'" in s)
