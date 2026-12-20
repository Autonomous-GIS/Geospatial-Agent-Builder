import os,sys,ctypes
lib=os.path.join(sys.prefix,'lib','libstdc++.so.6'); print(lib); h=ctypes.CDLL(lib,mode=ctypes.RTLD_GLOBAL); print(h)
import matplotlib; print(matplotlib.__version__)