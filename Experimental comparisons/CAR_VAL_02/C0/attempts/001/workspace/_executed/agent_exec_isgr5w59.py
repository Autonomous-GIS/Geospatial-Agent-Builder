import os
os.environ['LOKY_MAX_CPU_COUNT']='2'
import geopandas as gpd,pandas as pd,numpy as np,mapclassify,matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib import patheffects
from matplotlib_scalebar.scalebar import ScaleBar
