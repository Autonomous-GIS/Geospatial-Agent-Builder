# Retrospective internal situation report: Hurricane Ida flooding, Lancaster County, PA

**Purpose:** Internal, retrospective screening from supplied files only. Not an operational update.

## Assessment

The supplied 2021 Ida footprint has 29 polygons covering **0.798 km²** in central Lancaster County. It intersects **5** 2020 census tracts. Area-weighted allocation of tract population gives **~864 residents** within the mapped footprint, assuming uniform population across each tract. This is not a verified count of people flooded, present at the time, displaced, or harmed.

The 2020–21 school point inventory has **0 of 114** points within the footprint. The nearest is Burrowes Sch at **~498 m straight-line**; that does not establish campus impact, access, or operating status.

The supplied daily Conestoga gauge file reports 317 cfs on 31 Aug, **13,800 cfs on 2 Sep 2021** (series maximum), and 1,850 cfs on 3 Sep. The CSV has no station coordinates, stage, datum, or flood threshold, so discharge is context only and does not verify the flood polygons.

## Tract screening (uniform-within-tract area allocation)

| 2020 census tract | 2020 population | Footprint overlap (km²) | Estimated population* |
|---|---:|---:|---:|
| Census Tract 134 | 3,016 | 0.385 | 559 |
| Census Tract 132.02 | 6,042 | 0.152 | 134 |
| Census Tract 133.01 | 4,471 | 0.228 | 114 |
| Census Tract 118.02 | 6,132 | 0.025 | 36 |
| Census Tract 2 | 3,019 | 0.008 | 21 |
| **Total / union area** | — | **0.798** | **864** |

*Estimate = 2020 tract population × intersected footprint area ÷ tract area. Uniform distribution is a simplifying assumption; this is a screening estimate, not an impact count.

## Data limitations and use

- Footprint source, derivation, resolution, timestamp, and observed-versus-modelled status are undocumented.
- No depth/duration, damage/loss, casualties, evacuation, road closure, shelter, or service-status records were provided.
- Tract population is from 2020; schools are 2020–21 point locations, not event-time status.
- Geometries were valid; footprint was fully inside tract coverage with no positive-area tract overlaps; computations used EPSG:26918.
- Only supplied files were used and not independently verified. This product is not an operational map, life-safety assessment, or complete impact record.

**Artifacts:** `ida_2021_lancaster_incident_map.png` and `.pdf`; this report `.pdf`; `tract_exposure_screening.csv`; gauge-window chart `.png`.
