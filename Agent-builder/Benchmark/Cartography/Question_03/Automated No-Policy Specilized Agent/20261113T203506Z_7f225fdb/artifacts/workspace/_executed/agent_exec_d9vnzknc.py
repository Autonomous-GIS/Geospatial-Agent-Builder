import os,sys,ctypes
lib=os.path.join(sys.prefix,'lib','libstdc++.so.6'); print(lib,os.path.exists(lib)); ctypes.CDLL(lib,mode=ctypes.RTLD_GLOBAL)
import matplotlib; print(matplotlib.__version__)