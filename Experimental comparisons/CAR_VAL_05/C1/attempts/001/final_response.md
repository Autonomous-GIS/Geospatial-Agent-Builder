Completed the final render and validation. The map and CSV agree on **50 unique site locations**; all 50 coordinates fall unambiguously within the county matching the supplied county FIPS. The 2024 subset contains **40,693 rows**, and site summaries range from **4.95 to 10.08 µg/m³** with **106–366 valid days** per site. The decision note is **253 words**.

- [map.png](map.png)
- [map_data.csv](map_data.csv)
- [decision_note.md](decision_note.md)
- [analysis.py](analysis.py)

The summary method and limits are documented in the note. In particular, county shading indicates monitoring support only; no-site counties are not represented as having low or zero PM₂.₅.