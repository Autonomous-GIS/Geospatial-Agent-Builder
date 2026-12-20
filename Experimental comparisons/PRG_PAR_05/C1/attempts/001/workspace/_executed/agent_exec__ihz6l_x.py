from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
test=r'''import numpy as np
from affine import Affine
from shapely.geometry import box
from analysis import inclusion_masks, estimate_array


def test_hand_square_center_and_touched_counts_and_class_total():
    # 4x4 unit grid, top-left origin (0,4); polygon covers central 2x2 pixels.
    tr=Affine(1,0,0,0,-1,4)
    geom=box(1,1,3,3)
    center,touched=inclusion_masks(geom,(4,4),tr)
    # Center rule is exactly the four cells whose centers lie within the square.
    assert center.sum()==4
    assert touched.sum() >= center.sum()
    vals=np.zeros((4,4),dtype=np.uint8)
    vals[1,1]=21; vals[1,2]=22; vals[2,1]=41; vals[2,2]=24
    valid=vals!=0
    out=estimate_array(vals,valid,{21,22,23,24},center,touched)
    assert out['center_valid_cells']==4
    assert out['center_developed_cells']==3
    assert out['center_developed_share_pct']==75.0
    assert out['all_touched_valid_cells']==4
    assert out['all_touched_developed_cells']==3
    assert out['all_touched_developed_share_pct']==75.0


def test_sliver_and_shared_valid_mask_nodata_exclusion():
    tr=Affine(1,0,0,0,-1,4)
    # narrow sliver crossing several cells without containing a cell center
    geom=box(1.45,0.1,1.55,3.9)
    center,touched=inclusion_masks(geom,(4,4),tr)
    assert center.sum()==0
    assert touched.sum()>0
    vals=np.full((4,4),21,dtype=np.uint8)
    valid=np.ones((4,4),bool); valid[0,1]=False
    out=estimate_array(vals,valid,{21,22,23,24},center,touched)
    assert out['center_valid_cells']==0
    assert np.isnan(out['center_developed_share_pct'])
    assert out['all_touched_valid_cells']==touched.sum()-int(touched[0,1])
    assert out['all_touched_developed_cells']==out['all_touched_valid_cells']
    assert out['all_touched_developed_share_pct']==100.0
    assert out['common_support_valid_cells']==out['all_touched_valid_cells']


def test_class_codes_are_categories_and_denominator_is_valid_cells():
    values=np.array([[21,22],[0,41]],dtype=np.uint8)
    valid=values!=0
    mask=np.ones((2,2),dtype=bool)
    out=estimate_array(values,valid,{21,22,23,24},mask,mask)
    assert out['center_valid_cells']==3
    assert out['center_developed_cells']==2
    assert abs(out['center_developed_share_pct']-200/3)<1e-10
    assert out['center_developed_cells']+1==out['center_valid_cells']
'''
(w/'test_analysis.py').write_text(test)
# execute estimator
import subprocess, sys
D=Path(os.environ['AGENT_DATA_DIR'])
cmd=[sys.executable,str(w/'analysis.py'),'--raster',str(D/'landcover_wa.tif'),'--tracts',str(D/'tracts_wa.gpkg'),'--output',str(w/'results.csv')]
p=subprocess.run(cmd,capture_output=True,text=True,timeout=240)
print('exit',p.returncode,'stdout',p.stdout,'stderr',p.stderr[:2000])