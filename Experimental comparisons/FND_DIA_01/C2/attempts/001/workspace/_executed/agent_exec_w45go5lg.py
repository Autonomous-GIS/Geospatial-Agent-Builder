from pathlib import Path
p=Path('ranking_audit.md')
s=p.read_text().replace('Nine tracts have reported total population zero; eight of those have missing income, and eight missing-income tracts have positive reported total population.', 'Nine tracts have reported total population zero; all nine have missing income, and the other eight missing-income tracts have positive reported total population.')
p.write_text(s)
print('corrected', 'all nine have missing income' in s)
