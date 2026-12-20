from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
s=s.replace('# Source grain: one row per site, channel (POC), and date. Multiple POCs are channels,\n# not additional physical locations. Validate coordinates stable across all source years.\nassert not df.duplicated(KEY + ["poc", "date_local"]).any(), "Duplicate site/POC/day rows"', '# Source grain includes sample duration: the same site/POC/date can have both 1-hour\n# and 24-hour records. Multiple POCs are channels, not additional physical locations.\n# Validate duplicate rows at the full input grain and stable coordinates across all years.\nassert not df.duplicated(KEY + ["poc", "date_local", "sample_duration"]).any(), "Duplicate site/POC/day/duration rows"')
p.write_text(s)
print('patched')