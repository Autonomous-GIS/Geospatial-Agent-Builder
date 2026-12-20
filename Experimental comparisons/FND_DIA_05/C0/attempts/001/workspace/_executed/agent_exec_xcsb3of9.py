import os,re
note='''# Decision note: Washington 2024 PM2.5 county rankings

**Conclusion.** Extreme-day and typical-concentration rankings agree only moderately, with meaningful county-specific reversals. They describe different features of the monitor record and should not be treated as interchangeable county exposure rankings.

**Method.** I used 2024 Washington observations labeled `24-HR BLK AVG` (µg/m³). At each site/date, I averaged repeated POC records to one site-day. “Typical” is the equal-weight mean of each site's 2024 mean (days equally weighted within site); “extreme” is the highest observed site-day mean in the county. Ranks run from 1 (highest) among counties with data. The overlapping `1 HOUR` series and intermittent `24 HOUR` series were not mixed into this comparison. `results.csv` includes every Washington county; blank ranks mean no eligible record, not zero PM2.5.

**Findings and support.** Only 12 of 39 counties have eligible monitors: 22 sites total, with 1–4 sites per monitored county. Coverage is temporally substantial (342–366 distinct monitored dates per county), but spatially sparse. Spearman rank correlation is 0.70; average absolute movement is 2.17 places, and 5 of 12 counties move by more than two places. Pierce is the clearest reversal: typical rank 6 versus extreme rank 1, driven by 76.9 µg/m³ at one site on July 5 (county typical 5.847). Yakima is highest on typical concentration and second on maximum; Okanogan ranks third on both. These maxima are observed events, not evidence of their cause or county-wide prevalence. More sites also create more opportunity to observe a high maximum.

**What ranks can represent.** The typical ranking compares annual averages at the included monitoring sites; the extreme ranking compares each monitored county's single highest site-day. Neither estimates exposure at every location or for residents, and neither supports ranking the 27 unmonitored counties. Unequal site placement, monitor counts, and the single-year window limit generalization. Interpret the numbers as monitor-supported 2024 comparisons—not definitive county-wide air-quality or health-risk standings.'''
path=os.path.join(os.environ['AGENT_WORKSPACE'],'decision_note.md')
open(path,'w').write(note+'\n')
print('words',len(re.findall(r"\b[\w’'-]+\b",note)))