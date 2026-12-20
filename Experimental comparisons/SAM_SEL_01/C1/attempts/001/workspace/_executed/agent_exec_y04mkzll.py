import inspect,esda.moran
src=inspect.getsource(esda.moran.Moran_Local.__init__)
print(src[-2200:])