from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'; s=p.read_text()
s=s.replace('''    a, _ = rio_mask(ds, [geom], crop=True, all_touched=False, filled=False, indexes=1)
    # rio_mask combines outside-polygon cells and the dataset's nodata mask.
    valid = ~np.ma.getmaskarray(a)
    return hist(np.asarray(a.data)[valid]), int(valid.size - valid.sum()), int(valid.sum())''','''    a, out_transform = rio_mask(ds, [geom], crop=True, all_touched=False, filled=False, indexes=1)
    # rio_mask combines outside-polygon cells and the dataset's nodata mask.
    valid = ~np.ma.getmaskarray(a)
    inside = geometry_mask([geom], out_shape=a.shape, transform=out_transform,
                           invert=True, all_touched=False)
    return hist(np.asarray(a.data)[valid]), int(inside.sum() - (inside & valid).sum()), int(inside.sum())''')
p.write_text(s)
