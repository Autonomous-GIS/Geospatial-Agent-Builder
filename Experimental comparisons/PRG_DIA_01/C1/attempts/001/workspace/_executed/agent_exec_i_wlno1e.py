import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'tiled_roads.py')
s=open(p).read()
s=s.replace('''            # Ownership handles a road exactly coincident with a tile edge: grid
            # ownership is lower-inclusive/upper-exclusive by floor(x / tile_size).
            points = shapely.point_on_surface(parts)
            px, py = shapely.get_x(points), shapely.get_y(points)
            owner_x = np.floor(px / tile_size_m).astype(np.int64)
            owner_y = np.floor(py / tile_size_m).astype(np.int64)
            owned = (owner_x == ix) & (owner_y == iy)
            zero_length_candidates += int(np.count_nonzero((~owned) & (lens <= ABS_TOL_M)))
''','''            # Only exact boundary-coincident fragments can have positive-length
            # overlap between closed tile boxes. Assign east/north-edge fragments
            # to the adjacent tile; retain all crossing/interior fragments here.
            bounds = shapely.bounds(parts)
            edge_eps = 1e-8  # metres; only numerical equality at the grid edge
            vertical_east = (np.abs(bounds[:, 0] - bounds[:, 2]) <= edge_eps) & (np.abs(bounds[:, 0] - x1) <= edge_eps)
            horizontal_north = (np.abs(bounds[:, 1] - bounds[:, 3]) <= edge_eps) & (np.abs(bounds[:, 1] - y1) <= edge_eps)
            owned = ~(vertical_east | horizontal_north)
            zero_length_candidates += int(np.count_nonzero((~owned) & (lens <= ABS_TOL_M)))
''')
s=s.replace('''- Ownership: line components are assigned to one cell using `floor(x / tile_size), floor(y / tile_size)` at a point on surface; this makes grid boundaries lower-inclusive / upper-exclusive and avoids double counting boundary-aligned pieces.''','''- Ownership: tile boxes are closed for intersection; positive-length components coincident with an east or north tile edge are omitted from that tile and retained by the adjacent tile. This gives lower/left-inclusive ownership for boundary-aligned fragments and prevents duplicate line length.''')
s=s.replace('''The direct reference applies the same county-boundary clipping and projected length calculation to each original feature without partitioning. Tiled values sum lineal tile fragments back by an internal source-row identifier.''','''The direct reference applies the same county-boundary clipping and projected length calculation to each original feature without partitioning. Tiled values sum lineal tile fragments back by an internal source-row identifier. Exact grid-edge line fragments are assigned once using the documented east/north-edge rule; ordinary crossing fragments are not discarded based on a representative-point test.''')
open(p,'w').write(s)
