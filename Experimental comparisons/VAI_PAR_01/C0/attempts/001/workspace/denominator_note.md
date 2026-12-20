# Centre County poverty estimate: denominator note

## Recommendation
Use the **poverty-status-universe** summary for a public-health report: **22,319 estimated people below poverty / 136,787 people in the poverty-status universe = 16.32%**. This denominator matches the population for which poverty status is tabulated. Do not describe it as a percentage of every county resident.

The alternative calculation, dividing the same estimated count by total population (**158,576**), is **14.07%**. It is not the appropriate poverty rate because total population includes residents for whom poverty status is not determined. It is lower by **2.24 percentage points** and should only be shown if explicitly labeled as a different, all-residents denominator.

## Method and checks
- Aggregated the 41 Centre County (FIPS 42027) tract records by summing the estimates; calculated the county rate as the sum of below-poverty estimates divided by the sum of the selected denominator. This is a ratio of summed counts, not an unweighted average of tract percentages.
- The tract inputs have an estimated total population of **158,576**, a summed poverty-status universe of **136,787**, and **22,319** estimated people below poverty.
- One tract has total population 3,879 but a poverty-status universe and below-poverty estimate of 0. It contributes to the all-residents denominator but not the poverty-status denominator or numerator; retain this distinction rather than treating total population as the poverty universe.
- The state tract geometry file contains the same 41 Centre County GEOIDs as the estimate table. Geometry was used only as a coverage check; the county figures are sums of the supplied tract estimates.

## Reporting caveat
The supplied table does not identify an ACS vintage/period or provide margins of error. Before publication, add the applicable estimate period/source citation and uncertainty (for example, the ACS margin of error) if available. These are survey estimates, not exact counts.
