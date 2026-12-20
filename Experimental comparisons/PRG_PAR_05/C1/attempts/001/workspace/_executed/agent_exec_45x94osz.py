import os
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); p=w/'test_analysis.py'; s=p.read_text()
a=s.index('def test_hand_square')
b=s.index('\ndef test_sliver',a)
new='''def test_hand_square_center_and_touched_counts_and_class_total():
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
'''
p.write_text(s[:a]+new+s[b:])
