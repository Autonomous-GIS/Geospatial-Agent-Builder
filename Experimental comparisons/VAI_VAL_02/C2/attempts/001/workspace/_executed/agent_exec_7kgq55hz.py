import inspect, esda
print(inspect.signature(esda.Moran_Local))
print(inspect.signature(esda.Moran))
from libpysal.weights import Queen, KNN
print(inspect.signature(Queen.from_dataframe)); print(inspect.signature(KNN.from_dataframe))