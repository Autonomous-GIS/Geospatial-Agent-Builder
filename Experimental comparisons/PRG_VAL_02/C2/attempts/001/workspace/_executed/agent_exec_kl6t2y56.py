import shapely, inspect
print(shapely.__version__)
print(hasattr(shapely,'transform'))
print(inspect.signature(shapely.transform) if hasattr(shapely,'transform') else None)
