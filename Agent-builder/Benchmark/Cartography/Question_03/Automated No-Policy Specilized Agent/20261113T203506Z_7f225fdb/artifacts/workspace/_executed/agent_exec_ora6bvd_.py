import os,sys,ctypes
h=ctypes.CDLL(os.path.join(sys.prefix,'lib','libstdc++.so.6'),mode=ctypes.RTLD_GLOBAL)
import matplotlib
print(matplotlib.__version__)