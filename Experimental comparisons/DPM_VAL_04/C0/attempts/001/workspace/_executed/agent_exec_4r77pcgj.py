import os
w=os.environ['AGENT_WORKSPACE']
note='''# Pinal County tract income-comparison eligibility audit

## Rule and scope
I interpret “income-comparison eligibility” as whether a tract has a usable value for `median_household_income_usd_est` in the supplied ACS table. A tract is eligible when that estimate is non-null and finite; missing-income tracts are excluded from income comparisons. This is a data-availability rule—not an income cutoff or a finding about eligibility for a program. The comparison therefore applies to tract median household income estimates only; it does not establish household-level income or poverty status.

## Results
The two inputs contain a matching set of 95 Pinal County tracts (Arizona state FIPS 04; county FIPS 021). Of these, **94 are eligible** and **1 is excluded**. Eligible tracts account for **465,438 of 469,006 residents (99.24%)** and **13,898.807 of 13,899.630 km² of land (99.994%)**. The excluded tract is **04021000903 (Census Tract 9.03)**: its population estimate is 3,568 and its Census land area is 822,139 m² (0.822 km²); its median-household-income estimate is missing.

## Coverage assessment
Coverage is very high by tract count, population, and land area, so a comparison of available tract income estimates captures nearly all of the supplied county population and land. It is nonetheless incomplete: the excluded tract has no income value and cannot be ranked or compared on this measure. Treat county conclusions as applying to observed tracts, not all Pinal tracts. Area is Census `ALAND` (land only, excluding water); population and income are supplied estimates. The inputs do not identify the ACS vintage or provide estimate uncertainty, so temporal comparability and statistical precision cannot be assessed here.

`results.csv` lists each tract with its decision and includes eligible, excluded, and all-tract summary rows. `analysis.py` reproduces the join, audit, and output.
'''
open(os.path.join(w,'decision_note.md'),'w').write(note)
print('words',len(note.split()))