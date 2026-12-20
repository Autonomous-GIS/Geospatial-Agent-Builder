The disagreement comes from a **measure mismatch**: Draft A maps the share of residents age 65+; Draft B maps the count of residents age 65+, despite the field being named `older_resident_share`. I matched both maps’ values to the supplied NTA data: Draft A matches the percentage field, while Draft B matches the person-count field.

For **share**, the highest point estimate is **Spring Creek–Starrett City**: 4,752 of 16,410 residents, or **29.0%**. For **count**, it is **Bay Ridge**: 16,669 older residents, or **19.6%** of its 84,838 residents. Bay Ridge has the larger count because its total population is much larger; that does not make it the highest-share neighborhood.

**Replacement map:** [Brooklyn older-adult share (PNG)](Workspace/brooklyn_older_adult_share_replacement.png)  
[Top 10 NTAs by share (CSV)](Workspace/brooklyn_older_adult_share_top10.csv)

The replacement maps age-65+ share using five fixed percentage bands and shows areas without estimates as missing, not as zero. It uses 2020–2024 ACS five-year estimates aggregated to NYC DCP 2020 NTA boundaries. These are exploratory NTA estimates, not official ACS NTA estimates; ACS margins of error were not propagated. Thus, Spring Creek–Starrett City is the highest **reported point estimate**, but the supplied data do not establish that it is statistically distinct from nearby high-share areas.
