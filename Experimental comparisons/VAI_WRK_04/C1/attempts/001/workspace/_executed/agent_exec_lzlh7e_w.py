import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
s=open(p).read()
s=s.replace('            "developed_pct_of_valid_land_reconciled": (100*adjusted[i]/tland if tland else np.nan),\n','')
s=s.replace("Percentages use each tract's valid rasterized land pixels as denominator; interpret with the support gap in mind.", "Raw tract percentages use each tract's valid rasterized land pixels as denominator; adjusted estimates are area totals only and are not separately constrained to each tract's land area. Interpret with the support gap in mind.")
open(p,'w').write(s)
print('edited')