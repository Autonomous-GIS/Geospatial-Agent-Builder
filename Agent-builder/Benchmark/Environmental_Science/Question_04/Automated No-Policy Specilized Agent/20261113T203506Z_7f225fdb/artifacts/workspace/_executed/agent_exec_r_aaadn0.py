from pyproj import Transformer
tr=Transformer.from_crs(5070,4326,always_xy=True)
for x,y in [(1687621,2016749),(1841347,2581918),(1780000,2300000)]: print(x,y,tr.transform(x,y))