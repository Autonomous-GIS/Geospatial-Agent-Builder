The supplied surfaces have **very similar broad regional patterns**, but the **eight-neighbor surface is smoother at the cell scale and slightly higher overall**. Both show lower estimates toward the north of the mapped area and higher estimates toward the south, including localized highs near some monitors. The eight-neighbor version softens some local contrasts; it does not shift the broad pattern wholesale.

On their shared grid (**43,766 valid cells**), the surfaces correlate at **0.978**. The eight-neighbor value is higher in **71%** of cells, by **0.089 µg/m³ on average**; the mean absolute difference is **0.147 µg/m³**. Absolute differences are at most **0.428 µg/m³ for 95% of cells**, though the largest is **1.433 µg/m³**. Adjacent-cell contrasts are lower in the eight-neighbor surface, consistent with less cell-scale roughness. The surface means are **6.172** (four neighbors) and **6.261 µg/m³** (eight neighbors); these summarize grid cells within the mapped support, not people or monitored locations.

The most consequential assumptions for reading the patterns are:

- **Neighbor count and power:** Both use IDW with power **2**, but using eight rather than four neighbors gives more distant monitors potential influence. This changes local contrasts and can smooth patterns; it does not establish that the eight-neighbor estimates are more accurate.
- **Monitor layout and distance-based influence:** IDW relies on distance and the observed monitor values. Uneven or clustered monitor placement can shape the interpolated patterns, while distance alone does not represent barriers, directional transport, or local emissions and terrain.
- **Neighborhood transitions:** The difference map has angular patches. These should not be interpreted as environmental boundaries; they may reflect changes in which monitors enter the fixed-neighbor sets, along with monitor geometry.
- **Time period and mapped support:** The supplied metadata identifies these as 2024 annual PM₂.₅ surfaces based on 69 training monitors, limited to their convex hull. They are not daily maps or evidence for conditions beyond that area. The approximately **2.26 km** grid spacing is not a measure of true spatial accuracy.

The metadata reports **18 withheld sites**, but their observations and locations were not supplied. So these comparisons show how sensitive the mapped estimates are to neighbor count; they do **not** establish which setting predicts better. Independent withheld-site validation would be needed for that choice.

Comparison figure: `Workspace/idw_4_vs_8_comparison.png`.
