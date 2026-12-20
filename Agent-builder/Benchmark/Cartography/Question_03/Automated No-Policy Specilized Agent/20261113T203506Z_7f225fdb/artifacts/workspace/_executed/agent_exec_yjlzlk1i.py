import os,sys,ctypes
h=ctypes.CDLL(os.path.join(sys.prefix,'lib','libstdc++.so.6'),mode=ctypes.RTLD_GLOBAL)
import matplotlib.pyplot as plt
import fitz,glob
print('ok imports')