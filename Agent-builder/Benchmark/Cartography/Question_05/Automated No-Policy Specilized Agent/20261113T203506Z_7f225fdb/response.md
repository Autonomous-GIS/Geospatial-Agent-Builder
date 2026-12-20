## Verdict

The draft **does not reliably communicate neighborhood coverage differences**. Its values match `park_property_m2` exactly for all 201 NTAs, so it maps absolute mapped area—not the proportion of each neighborhood covered. That can make larger neighborhoods or neighborhoods containing large parks appear to have more coverage. The draft’s colorbar also omits units.

## Final map

The revised map uses the supplied `park_property_fraction` field to show **mapped park-property share of each NTA area**, with an ordered percentage legend, zero distinguished from missing data, and borough medians.

- PNG: `Workspace/park_property_coverage_final.png`
- PDF: `Workspace/park_property_coverage_final.pdf`
- NTA-level values and classes: `Workspace/park_property_coverage_by_nta.csv`

The unweighted median neighborhood shares are **5.1% in the Bronx, 3.2% in Brooklyn, and 2.4% in Queens**. They describe the typical NTA in each borough—not the share of residents with park access. The map distinguishes 13 NTAs with zero mapped park-property area from missing data.

**Planning limitation:** The measure represents mapped property area, not confirmed public access, park quality, proximity, or per-capita adequacy. The supplied files do not state the park-property inventory date. The area fraction was checked against the supplied area fields with unit conversion; the maximum difference was about 0.06 percentage points.
