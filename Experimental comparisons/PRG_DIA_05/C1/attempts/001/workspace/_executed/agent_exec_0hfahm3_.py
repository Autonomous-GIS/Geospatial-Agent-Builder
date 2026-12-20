try:
 import geographiclib
 print('geographiclib',geographiclib.__version__)
except Exception as e: print(type(e).__name__,e)