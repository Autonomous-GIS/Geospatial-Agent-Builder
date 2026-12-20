import pandas as pd, numpy as np, geopandas as gpd, matplotlib.pyplot as plt, matplotlib as mpl
from matplotlib.patches import Patch
from matplotlib import patheffects
from pathlib import Path
import os
W=Path(os.environ['AGENT_WORKSPACE'])
# t and roads, pairs, agg variables are in this execution? fresh process each call, so rebuild saved from scratch
