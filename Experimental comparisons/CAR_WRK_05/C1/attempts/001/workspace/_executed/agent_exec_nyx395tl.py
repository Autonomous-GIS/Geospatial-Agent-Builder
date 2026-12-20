import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm,ListedColormap
import numpy as np
c=ListedColormap(['#5a9fc5','#d73027','#d6c98e','#25854a','#e8a948','#68b8a5']); n=BoundaryNorm(np.arange(-.5,6.5,1),6)
for i in range(6): print(i,n(i),c(n(i)))
