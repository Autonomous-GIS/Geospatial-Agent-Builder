import esda,libpysal,inspect
from esda import Moran,Moran_BV
print('versions',esda.__version__,libpysal.__version__)
print('Moran',inspect.signature(Moran))
print('Moran_BV',inspect.signature(Moran_BV))
print((Moran_BV.__doc__ or '')[:1700])