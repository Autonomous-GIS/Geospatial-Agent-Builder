import os,pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'; s=p.read_text().replace('from rasterio.windows import from_bounds, bounds as window_bounds','from rasterio.windows import from_bounds').replace("VALID = set(range(11, 96))     # classified land-cover codes; 0 is treated as NoData\n",''); p.write_text(s)
