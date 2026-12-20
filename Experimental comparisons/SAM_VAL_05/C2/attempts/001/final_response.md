The analysis was rerun and the deliverables validated: `results.csv` contains 95 tract records and two global-test summaries; `decision_note.md` is under 400 words.

Both neighborhood definitions indicate positive clustering beyond the permutation null: Moran’s *I* = **0.555** for Queen contiguity and **0.471** for four-nearest-tract weights. Both tests returned **p = 0.0001** using 9,999 permutations. The result is consistent across these definitions, but is conditional on the supplied land-cover classes and tract geography; the raster’s product and vintage are undocumented.

Files in `AGENT_WORKSPACE`:
- `results.csv`
- `decision_note.md`
- `analysis.py`