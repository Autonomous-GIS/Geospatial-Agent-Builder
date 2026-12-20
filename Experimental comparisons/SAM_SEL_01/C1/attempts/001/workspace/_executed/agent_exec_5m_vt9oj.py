import inspect,esda,libpysal
from esda import Moran,Moran_Local
print(esda.__version__,libpysal.__version__)
print(inspect.signature(Moran)); print(inspect.signature(Moran_Local))