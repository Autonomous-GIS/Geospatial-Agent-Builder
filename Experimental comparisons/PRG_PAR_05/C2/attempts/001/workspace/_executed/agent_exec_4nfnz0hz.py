import os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text().replace('def _counts_for_geometry(ds, geom, developed_classes: set[int]) -> dict:', 'def _counts_for_geometry(ds, geom, developed_classes: set[int], band: int = 1) -> dict:').replace('arr = ds.read(1, window=win, masked=True)', 'arr = ds.read(band, window=win, masked=True)').replace('    aligned = zones.to_crs(rasterio.crs.CRS.from_epsg(4326)) if False else zones\n    # CRS alignment', '    # CRS alignment').replace('counts = _counts_for_geometry(ds, geom, classes)', 'counts = _counts_for_geometry(ds, geom, classes, band=band)')
p.write_text(s)
