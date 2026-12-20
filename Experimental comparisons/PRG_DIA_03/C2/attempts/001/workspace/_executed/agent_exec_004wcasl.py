from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text().replace('from rasterio.windows import intersects','from rasterio.errors import WindowError\nfrom rasterio.windows import intersection')
s=s.replace('''        if not intersects(block, bound):
            continue
        win = block.intersection(bound)''','''        try:
            win = intersection(block, bound)
        except WindowError:
            continue''')
p.write_text(s)
