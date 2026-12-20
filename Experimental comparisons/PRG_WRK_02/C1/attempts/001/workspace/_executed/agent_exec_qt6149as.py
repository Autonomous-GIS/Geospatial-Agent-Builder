from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'terrain_cover_pipeline.py'
s=p.read_text()
s=s.replace('def summarize(slope: np.ndarray, landcover: np.ndarray, valid: np.ndarray) -> list[dict]:\n', 'def summarize(slope: np.ndarray, landcover: np.ndarray, valid: np.ndarray,\n              pixel_area_m2: float = 900.0) -> list[dict]:\n')
s=s.replace("'area_ha': float(v.size * 900.0 / 10000.0),", "'area_ha': float(v.size * pixel_area_m2 / 10000.0),")
s=s.replace("        if lc.crs is None:\n            raise ValueError('Land-cover raster has no CRS')\n", "        if lc.crs is None:\n            raise ValueError('Land-cover raster has no CRS')\n        if not lc.crs.is_projected or lc.crs.linear_units != 'metre':\n            raise ValueError('Target land-cover grid must use a projected CRS in metres for slope and area')\n")
s=s.replace("            elev_scale, elev_offset = float(elev.scales[0]), float(elev.offsets[0])\n        # Crop away halo after estimating derivatives.\n", "            elev_scale, elev_offset = float(elev.scales[0]), float(elev.offsets[0])\n        # Rasterio warps stored samples; explicitly apply any physical-value encoding.\n        dem = dem * np.float32(elev_scale) + np.float32(elev_offset)\n        # Crop away halo after estimating derivatives.\n")
s=s.replace("        slope_halo, slope_valid_halo = horn_slope_degrees(dem, dem_valid, 30.0, 30.0)\n", "        cell_x, cell_y = abs(float(lc.res[0])), abs(float(lc.res[1]))\n        pixel_area_m2 = cell_x * cell_y\n        slope_halo, slope_valid_halo = horn_slope_degrees(dem, dem_valid, cell_x, cell_y)\n")
s=s.replace("        rows = summarize(slope, lc_crop, joint)\n", "        rows = summarize(slope, lc_crop, joint, pixel_area_m2=pixel_area_m2)\n")
s=s.replace("'slope_method': 'Horn 3x3, degrees, using 30 m horizontal spacing; full 3x3 elevation neighborhood required',", "'slope_method': f'Horn 3x3, degrees, using grid spacing {cell_x:g} by {cell_y:g} metres; full 3x3 elevation neighborhood required',\n            'pixel_area_m2': pixel_area_m2,")
p.write_text(s)
