import os
w=os.environ['AGENT_WORKSPACE']
note='''# Pinal County income-comparison eligibility audit

**Decision rule.** A tract is eligible when `median_household_income_usd_est` is present in the supplied ACS table. A missing estimate is excluded; no zero-population rule, income cutoff, sentinel recoding, or imputation was applied. Population is the supplied total-population estimate. Land area is Census `ALAND` in square metres, converted to km²; water area is not included.

**Coverage.** The boundary file identifies 95 Pinal County tracts (Arizona 04 / county 021). All 95 have exactly one matching ACS row and vice versa. There are 94 eligible tracts (98.95%) and 1 excluded (1.05%). Eligible tracts account for 465,438 of 469,006 estimated residents (99.24%) and 13,898.807 of 13,899.630 km² of land (99.994%). The excluded tract is Census Tract 9.03 (`04021000903`): population estimate 3,568; land 822,139 m² (0.822 km²); median household income is missing. Thus coverage is near-complete by tract count and population, and almost complete by land area, but the missing tract has a nontrivial population.

**Validation and limits.** The input tract and ACS GEOID sets reconcile one-to-one, with no duplicate tract identifiers; population and ALAND are present and nonnegative. `results.csv` contains one row per tract plus eligible/excluded/countywide summary rows. The supplied files do not identify an ACS vintage or provide income margins of error, so this audit establishes availability/coverage only—not estimate precision, temporal comparability, or statistical significance. The poverty-universe value of zero in the excluded tract is not used to infer a population or income value.
'''
open(os.path.join(w,'decision_note.md'),'w').write(note)
print(len(note.split()))