import numpy as np
from affine import Affine
from shapely.geometry import box
from analysis import inclusion_masks, estimate_array

def test_hand_square_center_and_touched_counts_and_class_total():
    # 4x4 unit grid, top-left origin (0,4). This square crosses pixel edges:
    # center rule selects 4 cells; all-touched selects the 3x3 block (9 cells).
    tr=Affine(1,0,0,0,-1,4); geom=box(0.2,1.2,2.2,3.2)
    center,touched=inclusion_masks(geom,(4,4),tr)
    assert center.sum()==4 and touched.sum()==9
    vals=np.zeros((4,4),dtype=np.uint8)
    vals[touched]=41
    vals[1,0]=21; vals[1,1]=22; vals[2,0]=24
    valid=vals!=0
    out=estimate_array(vals,valid,{21,22,23,24},center,touched)
    assert out['center_valid_cells']==4 and out['center_developed_cells']==3
    assert out['center_developed_share_pct']==75.0
    assert out['all_touched_valid_cells']==9 and out['all_touched_developed_cells']==3
    assert abs(out['all_touched_developed_share_pct']-100/3)<1e-10
    assert out['common_support_valid_cells']==9

def test_sliver_and_shared_valid_mask_nodata_exclusion():
    tr=Affine(1,0,0,0,-1,4); geom=box(1.2,0.1,1.3,3.9)
    center,touched=inclusion_masks(geom,(4,4),tr)
    assert center.sum()==0 and touched.sum()>0
    vals=np.full((4,4),21,dtype=np.uint8); valid=np.ones((4,4),bool); valid[0,1]=False
    out=estimate_array(vals,valid,{21,22,23,24},center,touched)
    assert out['center_valid_cells']==0 and np.isnan(out['center_developed_share_pct'])
    assert out['all_touched_valid_cells']==touched.sum()-int(touched[0,1])
    assert out['all_touched_developed_cells']==out['all_touched_valid_cells']
    assert out['all_touched_developed_share_pct']==100.0
    assert out['common_support_valid_cells']==out['all_touched_valid_cells']

def test_class_codes_are_categories_and_denominator_is_valid_cells():
    values=np.array([[21,22],[0,41]],dtype=np.uint8); valid=values!=0; mask=np.ones((2,2),bool)
    out=estimate_array(values,valid,{21,22,23,24},mask,mask)
    assert out['center_valid_cells']==3 and out['center_developed_cells']==2
    assert abs(out['center_developed_share_pct']-200/3)<1e-10
    assert out['center_developed_cells']+1==out['center_valid_cells']
