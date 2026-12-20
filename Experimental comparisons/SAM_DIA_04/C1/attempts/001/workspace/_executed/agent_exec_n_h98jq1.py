import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
s=open(p).read()
s=s.replace("'numerator':unweighted, 'denominator':int(usable.sum()),\n         'denominator_unit':'tracts',", "'numerator':unweighted, 'numerator_unit':'sum of tract percentages (percentage points)',\n         'denominator':int(usable.sum()), 'denominator_unit':'tracts',")
s=s.replace("'numerator':int(cell_dev.sum()), 'denominator':int(cell_valid.sum()),\n         'denominator_unit':'valid raster cells',", "'numerator':int(cell_dev.sum()), 'numerator_unit':'developed valid cells',\n         'denominator':int(cell_valid.sum()), 'denominator_unit':'valid raster cells',")
s=s.replace("'numerator':direct_dev_area, 'denominator':direct_valid_area,\n         'denominator_unit':'m2 of valid raster-cell area',", "'numerator':direct_dev_area, 'numerator_unit':'m2 developed',\n         'denominator':direct_valid_area, 'denominator_unit':'m2 of valid raster-cell area',")
open(p,'w').write(s)
