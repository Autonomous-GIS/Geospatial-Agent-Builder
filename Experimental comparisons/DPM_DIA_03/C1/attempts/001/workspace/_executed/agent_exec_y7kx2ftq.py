from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
needle='add("Bands / dtype", f\'{e["count"]} / {e["dtype"]}\', f\'{l["count"]} / {l["dtype"]}\',\n    "Both single-band; elevation continuous-looking float, land-cover integer categories.")\n'
repl=needle+'add("Scale / offset", f\'{e["scales"]} / {e["offsets"]}\', f\'{l["scales"]} / {l["offsets"]}\',\n    "Stored scale/offset are identity; physical units and data meaning are not provided by raster tags.")\n'
assert needle in s
p.write_text(s.replace(needle,repl))
