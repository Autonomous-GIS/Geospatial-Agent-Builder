from pathlib import Path
import os
w=Path(os.environ['AGENT_WORKSPACE'])
note='''# Pinal County tract screening — decision note

## Decision
**Yes, suitable for targeted preliminary field review; not robust enough to establish a service-access deficit.** The screen identifies two spatially connected candidate groups (4 of 95 tracts) with 14,975 estimated residents, including 2,620 estimated below poverty. The combined poverty-universe rate is 17.6%.

## Screen and locations
“Relatively high poverty” means a tract poverty rate (estimated below poverty / poverty universe) at or above the Pinal County 75th percentile, **14.98%**. “Limited proximity” means a tract polygon centroid more than **30 km straight-line** from the nearest Arizona facility recorded OPEN. All Arizona OPEN facilities were considered, including facilities outside Pinal County and all recorded facility types. Tracts were grouped by polygon queen contiguity; this is a connected-component screen, not a statistical cluster test.

- **P01, eastern Pinal:** tracts 22 and 24 (GEOIDs 04021002200, 04021002400); population **6,203**, estimated below poverty **1,174** (weighted rate **19.1%**); nearest-facility distances **34.5–48.7 km**.
- **P02, western Pinal:** tracts 9414.01 and 9414.02 (GEOIDs 04021941401, 04021941402); population **8,772**, estimated below poverty **1,446** (weighted rate **16.6%**); distances **33.3–37.0 km**.

## Robustness and caveats
The same two pairs result using rook rather than queen contiguity; each pair shares a substantial boundary. At the 80th poverty percentile and 30 km, P02 remains a pair while only one P01 tract qualifies. At 20 km the p75 screen expands to 10 tracts/four components; at 40 km only one singleton remains. Thus the pattern is adjacency-robust but materially distance-threshold-dependent. P01's nearest recorded OPEN facilities are psychiatric; P02's are critical-access/general acute. Record status and type do not establish current operation, service capability, or emergency access. One tract with a zero poverty universe was excluded from rate ranking. ACS vintage/uncertainty and facility effective date are not identified in the inputs.

Use these locations to prioritize facility-inventory verification and local checks, then validate with road travel times, facility capability/availability, tract-level population distribution, and current data before operational decisions. Straight-line proximity is not travel time.
'''
(w/'decision_note.md').write_text(note)
print('words',len(note.split()))