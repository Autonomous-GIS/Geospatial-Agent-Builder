from pathlib import Path
p=Path(__import__('os').environ['AGENT_WORKSPACE'])/'align_study_rasters.py'
s=p.read_text()
s=s.replace('''        if not np.can_cast(np.asarray(lc_nodata).dtype, landcover.dtype, casting="same_kind"):
            raise ValueError("Land-cover NoData is not representable in source dtype")
        landcover = landcover.copy()
''','''        if np.issubdtype(landcover.dtype, np.integer):
            numeric_nodata = float(lc_nodata)
            limits = np.iinfo(landcover.dtype)
            if not numeric_nodata.is_integer() or not (limits.min <= numeric_nodata <= limits.max):
                raise ValueError("Land-cover NoData is not representable in source dtype")
            lc_nodata = int(numeric_nodata)
        landcover = landcover.copy()
''')
p.write_text(s)
print('updated')