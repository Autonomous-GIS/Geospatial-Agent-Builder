import os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'; s=p.read_text()
s=s.replace('from typing import Iterable, Sequence', 'from typing import Iterable')
s=s.replace('from rasterio.features import geometry_mask, geometry_window', 'from rasterio.features import geometry_mask, geometry_window\nfrom rasterio.errors import WindowError')
s=s.replace('''    except Exception as exc:
        # A zone outside the raster has no support; other errors should not be hidden.
        from rasterio.errors import WindowError
        if isinstance(exc, WindowError):
            return {"center_valid": 0, "center_developed": 0,
                    "all_touched_valid": 0, "all_touched_developed": 0}
        raise''', '''    except WindowError:
        # A zone outside the raster has no support.
        return {"center_valid": 0, "center_developed": 0,
                "all_touched_valid": 0, "all_touched_developed": 0}''')
s=s.replace('''        aligned = zones.to_crs(ds.crs)
        det = ds.transform.a * ds.transform.e - ds.transform.b * ds.transform.d
        cell_area_m2 = abs(float(det))''', '''        if ds.crs is None or not ds.crs.is_projected:
            raise ValueError("Raster CRS must be projected to report metric area")
        aligned = zones.to_crs(ds.crs)
        # Convert projected coordinate units (metres, feet, etc.) to square metres.
        _, metres_per_unit = ds.crs.linear_units_factor
        unit_area_factor = float(metres_per_unit) ** 2
        det = ds.transform.a * ds.transform.e - ds.transform.b * ds.transform.d
        cell_area_m2 = abs(float(det)) * unit_area_factor''')
s=s.replace('"zone_area_km2": float(geom.area) / 1e6,', '"zone_area_km2": float(geom.area) * unit_area_factor / 1e6,')
p.write_text(s)
