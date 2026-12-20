from pathlib import Path
import os
q=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=q.read_text()
s=s.replace('import os\nfrom pathlib import Path\nimport numpy as np', 'import os\nimport json\nfrom pathlib import Path\nimport numpy as np')
s=s.replace('assert len(pop) == 67 and pop["GEOID"].is_unique and pop["population_2024"].gt(0).all()\n', 'assert len(pop) == 67 and pop["GEOID"].is_unique and pop["population_2024"].gt(0).all()\nwith open(DATA / "counties.geojson", encoding="utf-8") as f:\n    geo = json.load(f)\ngeoids = {int(feat["properties"]["GEOID"]) for feat in geo["features"] if str(feat["properties"]["GEOID"]).startswith("12")}\nassert geoids == set(pop["GEOID"]), "Florida population table and county geometry do not align"\n')
s=s.replace('# Explicit differences and rank sensitivity.\nout[', '# The open-only view has no CLOSED records by construction; avoid redundant columns.\nout = out.drop(columns=["open_open_records", "open_closed_records"])\n\n# Explicit differences and rank sensitivity.\nout[')
q.write_text(s)
