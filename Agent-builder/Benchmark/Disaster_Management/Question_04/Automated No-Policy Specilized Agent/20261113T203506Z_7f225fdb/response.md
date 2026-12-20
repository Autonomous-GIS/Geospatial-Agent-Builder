## Assessment

The draft gives **691,230 exposed residents** against a stated study-area population of **552,984**: **138,246 more than the total**, or **25% above it**. If exposed residents are meant to be a subset of residents in that same area and population universe, the draft is internally inconsistent.

The supplied `lancaster_2020_population_tracts.gpkg` supports the stated total: its 116 tract population values (`P1_001N`) sum to **552,984**. The supplied `ida_2021_lancaster_footprint.gpkg` has 29 valid polygons and intersects **five** tracts.

## Alternative estimate

I dissolved the footprint, intersected it with the tract polygons, and allocated each intersected tract’s population by the fraction of its polygon area overlapped. This gives an **area-weighted screening estimate of about 864 residents**. The footprint overlap is about **0.798 km²**. Repeating the calculation in an independent equal-area projection gives essentially the same estimate.

A calculation using Census land area as the tract denominator gives about **913**. This is a sensitivity check—not a confidence interval—because the supplied evidence does not separate land from water within the footprint. The main estimate assumes residents are distributed uniformly within each tract; the data do not establish that assumption, so **864 is not a verified count of people flooded**.

## What is demonstrated, and what remains unknown

**Demonstrated by the supplied files:** the tract populations sum to the stated total, and the draft exposure exceeds that total. The excess is therefore incompatible with the stated total if both figures describe the same population and geography.

**Not demonstrated:** why the draft is too high. Duplicate counts, an incorrect join or aggregation, a units or denominator problem, or different definitions or geographic universes are possible explanations, but the supplied files do not document the draft’s calculation. The filenames indicate 2020 population data and a 2021 footprint; they do not establish temporal comparability or the footprint’s production method.

The tract-by-tract calculation is in `Workspace/lancaster_flood_exposure_tract_overlay.csv`; the analysis record is in `Workspace/skill_task_state.json`.
