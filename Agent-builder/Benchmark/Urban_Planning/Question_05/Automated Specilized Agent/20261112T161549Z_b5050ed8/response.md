## No—the allocations do not establish equitable school access

They describe **where housing units are allocated across NTAs**, not how easily future residents could reach an eligible school or whether schools could serve them. They also do not specify an equity standard, such as comparable travel times, adequate available seats, or access adjusted for need.

## What the supplied data show

Using the 50 Bronx 2020 Neighborhood Tabulation Areas (NTAs), the supplied estimated-population layer, the scenario definitions, and the school-point layer:

- **Population-proportional scenario:** It allocates 12,000 units in proportion to estimated population—about **8.54 units per 1,000 estimated residents** in each NTA with a nonzero estimate. That makes housing allocation proportional to population, not to school availability or access.
- **Equal-per-NTA scenario:** It allocates **240 units to each NTA**. Eight NTAs have zero estimated residents, so the scenario assigns **1,920 units (16% of the total)** to those areas. That warrants a siting and feasibility check; a zero estimate does not prove that housing cannot be built there.
- **Crude location comparison:** Among the 42 NTAs with nonzero population estimates, the median is about **3 school records per 10,000 estimated residents**, ranging from 0 to 26.7. This is a count ratio, not an access measure. Small populations can produce extreme rates: the highest is one record for an NTA with an estimated population of 374. The denominator is total estimated population, not school-age children.

The school layer contains **484 records at 301 distinct point coordinates**, and the record counts reconcile to the NTA summaries. However, the layer’s listed fields do not establish school status, public-school eligibility, or source date. The findings therefore depend on whether the inventory is complete, current, and appropriate for the public-school question. Nor do its record counts show how many seats are available.

## What remains unmeasured

A stronger comparison would need:

- **Student demand:** school-age population by age or grade, current enrollment, and assumptions about the occupancy and household mix of the new housing.
- **Usable school supply:** available seats, crowding, grade span, operating status, admissions or catchment rules, and relevant programs.
- **Actual travel access:** precise housing sites and mode-specific travel times or distances, including street connections, crossings, barriers, safety, and transit where relevant.
- **A defined equity test:** for example, whether neighborhoods have comparable access, sufficient seats, or access relative to need.
- **Implementation details:** buildable sites and timing, plus relevant schools and demand across NTA boundaries. A school’s location inside an NTA does not determine which nearby residents can reach or enroll in it.

**Conclusion:** Neither scenario can be identified as the more equitable one from these inputs alone. The results support a preliminary neighborhood-level screen, not a finding about access. A capacity-aware, network-based analysis using exact housing sites, projected student demand, school eligibility, and an explicit equity standard would be needed. The NTA screening table is saved at `Workspace/hypothetical_bronx_school_screen.csv`.
