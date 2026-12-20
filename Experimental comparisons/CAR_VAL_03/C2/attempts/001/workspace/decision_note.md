# Decision note — 2024 PM₂.₅ observation completeness

## Result
The supplied daily-observation table contains four recorded physical PM₂.₅ sites with at least one non-null daily-mean record in King County (FIPS 53033) during 2024. All four fall in the **at least 75%** class:

| Site number | Observed days | Completeness | Class |
|---:|---:|---:|---|
| 30 | 359 / 366 | 98.1% | At least 75% |
| 57 | 361 / 366 | 98.6% | At least 75% |
| 69 | 359 / 366 | 98.1% | At least 75% |
| 80 | 351 / 366 | 95.9% | At least 75% |

## Definition and method
Completeness is the number of distinct 2024 `date_local` calendar dates at a physical site with at least one non-null `pm25_daily_mean`, divided by 366 (2024 is a leap year), multiplied by 100. Sites are grouped by county and `site_num`; multiple POCs / duration records at the same site do not inflate the date count. The source has 2,991 King County 2024 rows but only 1,430 unique site-days across the four sites, so counting rows would overstate coverage. The provided county boundary was used for context; points were transformed from geographic coordinates to EPSG:26910 for mapping. Classes are `<25%`, `25–<75%`, and `≥75%`.

## Interpretation limits
This describes record presence in the supplied file, not instrument uptime, validated completeness under a regulatory protocol, measurement quality, ambient PM₂.₅ levels, exposure, or representativeness. The input includes multiple sample-duration values and supplies no quality-flag, method-comparability, or completeness metadata; no additional validity thresholds were imposed. “Recorded sites” means sites found in this input, not an independently verified inventory of every site operating in King County. Labels are site numbers, not facility names. Points show observation locations only; no interpolation or inference to unsampled places was made.

## Reproduction
Run `python analysis.py` in the provided environment with `AGENT_DATA_DIR` and `AGENT_WORKSPACE` set. Inputs remain unchanged; the script regenerates `map.png` and `map_data.csv` and checks the exported values and geometry.
