import os,pathlib,numpy as np,rasterio,math
root=pathlib.Path(os.environ['AGENT_DATA_DIR']);ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
with rasterio.open(root/'landcover_pa.tif') as src,rasterio.open(ws/'centre_landcover_aligned.tif') as out:
 col=round((out.transform.c-src.transform.c)/src.transform.a); row=round((src.transform.f-out.transform.f)/-src.transform.e)
 a=src.read(1,window=((row,row+out.height),(col,col+out.width)),masked=True)
 b=out.read(1,masked=True)
 av=~np.ma.getmaskarray(a); bv=~np.ma.getmaskarray(b)
 # source values exactly maintained where output is valid; no mask on output where source invalid
 print('source window offsets',row,col,'same valid/value',bool(np.array_equal(av[bv],np.ones(bv.sum(),dtype=bool)) and np.array_equal(a.data[bv],b.data[bv])), 'source valid unexpectedly output valid',int(np.count_nonzero(bv&~av)))
