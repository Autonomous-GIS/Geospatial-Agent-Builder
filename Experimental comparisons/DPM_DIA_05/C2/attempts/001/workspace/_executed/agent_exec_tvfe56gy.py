from math import *
ft=80032672.55572885; inside=79125926.68003342; outside=906745.87569543
m_per_usft=1200/3937
for v in [ft,inside,outside]: print('ft',v,'m',v*m_per_usft,'statute_mi',v*m_per_usft/1609.344,'survey_mi',v/5280)
print('mi delta',ft/5280-ft*m_per_usft/1609.344)
