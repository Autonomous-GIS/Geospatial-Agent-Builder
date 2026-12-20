import os,pathlib
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); p=ws/'compare_developed_area.py'; s=p.read_text()
s=s.replace('from shapely.geometry import Polygon, shape\nfrom shapely.ops import transform as transform_geometry','from shapely import transform as transform_geometry\nfrom shapely.geometry import Polygon, shape')
s=s.replace('transform * (col, row), transform * (col + 1, row),\n               transform * (col + 1, row + 1), transform * (col, row + 1)','transform @ (col, row), transform @ (col + 1, row),\n               transform @ (col + 1, row + 1), transform @ (col, row + 1)')
s=s.replace('projected = transform_geometry(transformer.transform, geometry)','projected = transform_geometry(geometry, transformer.transform, interleaved=False)')
p.write_text(s)
print('updated')