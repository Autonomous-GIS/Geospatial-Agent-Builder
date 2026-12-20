from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'brooklyn_explorer'/'index.html'
s=p.read_text().replace('#fff;stroke:#fff;stroke-width:1.6;vector-effect:non-scaling-stroke;cursor:pointer}', '#fff;stroke-width:1.6;vector-effect:non-scaling-stroke;cursor:pointer}')
# add keyboard focus styling and preserve non-scaling marker outline
s=s.replace('.school-dot:hover,.school-dot.selected{fill:#a43e14;stroke:#39231b;stroke-width:2.3}', '.school-dot:hover,.school-dot.selected{fill:#a43e14;stroke:#39231b;stroke-width:2.3}.park-shape:focus-visible{stroke:#111;stroke-width:3}.school-dot:focus-visible{stroke:#111;stroke-width:3}')
s=s.replace('<svg id="map" viewBox="0 0 1000 760" role="img" aria-label="Map of Brooklyn park properties and public school locations">','<svg id="map" viewBox="0 0 1000 760" role="group" aria-label="Interactive map of Brooklyn park properties and public school locations">')
p.write_text(s)
print('accessibility markup patched')