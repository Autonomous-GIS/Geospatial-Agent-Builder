## Summary

**The broad pattern is reasonably stable; exact neighborhood rankings are not.** Across two representations of each Brooklyn neighborhood’s location, rank agreement is high (Spearman **0.85**), but some NTAs move substantially.

I compared **69 Brooklyn 2020 NTAs** using (1) each polygon’s centroid and (2) an interior point guaranteed to fall within the NTA. For each point, I measured straight-line distance to the nearest mapped NYC park-property polygon, using all **2,061** properties in the supplied NYC layer so properties across borough boundaries could count. Distances were calculated in EPSG:2263 and converted to meters; rank 1 is nearest, with ties assigned average ranks.

- Median rank change: **3 places**; **56 of 69** NTAs shift by no more than 10 places.
- The top quartiles share **14 of 17** NTAs; the bottom quartiles share **14 of 18**.
- The largest change is **52 rank positions**.
- Median distance is similar—**217 m** from centroids and **222 m** from interior points—but individual distances can differ: the median absolute difference is about **42 m**, with a maximum of **1.61 km**.

For example, **Spring Creek–Starrett City** ranks around 5th using its centroid, which lies within Spring Creek Park, and 57th using its interior point, about **395 m** from the nearest mapped property. Nine NTAs have zero distance under each representation, creating tied ranks; these points fall within or on mapped property footprints.

## Interpretation and limits

These rankings describe the proximity of **two kinds of representative NTA points** to mapped property boundaries. They do **not** rank Brooklyn residents’ actual access to parks. The supplied population figures are neighborhood aggregates, not within-neighborhood resident locations, so I could not construct population-weighted points. Nor does distance to a property boundary account for entrances, routes, barriers, travel mode, opening hours, eligibility, capacity or usable park space.

The distinction matters for this property layer: its records state that public accessibility is not certified, and include categories such as gardens and parkways. For instance, the nearest mapped property to the interior point in **Jamaica Bay (West)** is labeled Belt Parkway/Shore Parkway. A nearby mapped property therefore need not be a usable park.

This is a **proximity screening**, conditional on the supplied geometries and point choices—not a resident-access assessment. The park layer’s date is not documented in the supplied materials. A resident-focused assessment would need populated origins within neighborhoods and network distances to verified public park entrances.

The 69-row comparison table is saved at `Workspace/brooklyn_park_proximity_rank_sensitivity.csv`.
