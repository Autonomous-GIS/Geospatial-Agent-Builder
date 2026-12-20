from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'developed_area.py'
s=p.read_text()
s=s.replace("    area_ok = np.isclose(\n        result['developed_area_m2'].to_numpy(),\n        result['developed_pixel_count'].to_numpy() * (result['valid_area_m2'].to_numpy() /\n            result['valid_pixel_count'].replace(0, np.nan).to_numpy()),\n        rtol=1e-12, atol=1e-8, equal_nan=True,\n    )", "    valid_n = result['valid_pixel_count'].to_numpy()\n    pixel_area = np.divide(\n        result['valid_area_m2'].to_numpy(), valid_n,\n        out=np.zeros(len(result), dtype=float), where=valid_n > 0,\n    )\n    expected_developed_area = result['developed_pixel_count'].to_numpy() * pixel_area\n    area_ok = np.isclose(\n        result['developed_area_m2'].to_numpy(), expected_developed_area,\n        rtol=1e-12, atol=1e-8,\n    )")
p.write_text(s)
print('patched', p.stat().st_size)
