# mesh_lib.py — Blender (bpy + bmesh). Helpers for direct low-poly mesh construction in sheet units.
#
# Extracted from the Tex Rivers corrective pass (driver 03, 2026-12-05), where they replaced primitive-based Forma
# parts (head, face decals, beard, hat, hair, neckerchief, cuffs, boots) with hand-placed vertex rings. Every builder
# writes into a bmesh in SHEET UNITS (X lateral, front = -Y, Z up, ground z = 0); `to_object` scales once to metres.
# Status: used in production, meshes inspected (0 zero-area, 0 non-manifold, 0 inverted); the resulting look was not
# yet approved at a gate when this was extracted. See references/direct-mesh-modeling.md.
#
# Use inside Blender (MCP execute_code or `blender -b master.blend --python build.py`):
#   import sys; sys.path.insert(0, '<skill>/scripts'); from mesh_lib import *
#   bm = bmesh.new(); loft(bm, [full_ring(lerp_half(HEAD, z), z) for z in ZS], cap0=(0,-6,199), cap1=(0,1,243))
#   retire(['head']); to_object('head', bm, 'skin', bpy.data.collections['Tex_Driver'], scale=0.0068)
import math

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def full_ring(half, z):
    """half: [(x, y), ...] from the front centre (x = 0) round the +X side to the back centre (x = 0).
    Returns the mirrored closed ring (front, +X side, back, -X side) at height z, counter-clockwise from above."""
    pts = [(x, y, z) for x, y in half]
    pts += [(-x, y, z) for x, y in reversed(half[1:-1])]
    return pts


def lerp_half(table, z):
    """table: [(z, half), ...] sorted by z ascending; linear interpolation of the half ring at height z
    (clamped at both ends). Lets later parts (beard, hair, decals) sit on the same surface as the head."""
    if z <= table[0][0]:
        return table[0][1]
    for (z0, h0), (z1, h1) in zip(table[:-1], table[1:]):
        if z0 <= z <= z1:
            t = (z - z0) / (z1 - z0)
            return [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in zip(h0, h1)]
    return table[-1][1]


def oval(cx, cy, rx, ry, z, n=10, jitter=None, sq=2.0, flat_front=False):
    """Closed ring of n points; sq > 2 gives a squarer superellipse, jitter a list of radius factors (breaks the
    machine-perfect circle of cloth rolls), flat_front puts a flat facet (not a vertex) at the front."""
    out = []
    for k in range(n):
        a = 2 * math.pi * k / n - math.pi / 2 + (math.pi / n if flat_front else 0)
        c, s = math.cos(a), math.sin(a)
        j = jitter[k % len(jitter)] if jitter else 1.0
        out.append((cx + rx * j * math.copysign(abs(c) ** (2 / sq), c), cy + ry * j * math.copysign(abs(s) ** (2 / sq), s), z))
    return out


def loft(bm, rings, cap0=None, cap1=None):
    """Quads between equal-length closed rings (bottom -> top). cap: None = n-gon, (x, y, z) = fan to that point
    (a pointed chin, a crown dent), False = open."""
    vs = [[bm.verts.new(p) for p in r] for r in rings]
    n = len(rings[0])
    for a, b in zip(vs[:-1], vs[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    for ring, cap in ((vs[0], cap0), (vs[-1], cap1)):
        if cap is False:
            continue
        if cap is None:
            bm.faces.new(ring)
        else:
            c = bm.verts.new(cap)
            for i in range(n):
                bm.faces.new((ring[i], ring[(i + 1) % n], c))
    return vs


def shell(bm, outer, inner):
    """Closed slab from two point grids (rows x cols): outer surface, inner surface and the boundary walls.
    Beard, hair cap, neckerchief front: outer = surface point + normal * thickness, inner = slightly inside."""
    O = [[bm.verts.new(p) for p in row] for row in outer]
    I = [[bm.verts.new(p) for p in row] for row in inner]
    R, C = len(O), len(O[0])
    for r in range(R - 1):
        for c in range(C - 1):
            bm.faces.new((O[r][c], O[r][c + 1], O[r + 1][c + 1], O[r + 1][c]))
            bm.faces.new((I[r][c], I[r + 1][c], I[r + 1][c + 1], I[r][c + 1]))
    for c in range(C - 1):
        bm.faces.new((O[0][c], I[0][c], I[0][c + 1], O[0][c + 1]))
        bm.faces.new((O[-1][c], O[-1][c + 1], I[-1][c + 1], I[-1][c]))
    for r in range(R - 1):
        bm.faces.new((O[r][0], O[r + 1][0], I[r + 1][0], I[r][0]))
        bm.faces.new((O[r][-1], I[r][-1], I[r + 1][-1], O[r + 1][-1]))


def tube(bm, outer, inner):
    """Closed tube wall with open ends (collar, cuff roll, boot shaft): outer and inner ring lists (bottom -> top,
    equal ring length), joined by rims at both ends."""
    O = [[bm.verts.new(p) for p in r] for r in outer]
    I = [[bm.verts.new(p) for p in r] for r in inner]
    n = len(outer[0])
    for G, rev in ((O, False), (I, True)):
        for a, b in zip(G[:-1], G[1:]):
            for i in range(n):
                q = (a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])
                bm.faces.new(q[::-1] if rev else q)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((O[0][j], O[0][i], I[0][i], I[0][j]))
        bm.faces.new((O[-1][i], O[-1][j], I[-1][j], I[-1][i]))


def hull(bm, pts):
    """Convex hull of a few hand-placed points: hair locks (root, widest, tip), knots, nose wedges, heel blocks."""
    vs = [bm.verts.new(p) for p in pts]
    res = bmesh.ops.convex_hull(bm, input=vs)
    for g in res.get('geom_unused', []) + res.get('geom_interior', []):
        if isinstance(g, bmesh.types.BMVert) and g.is_valid and not g.link_faces:
            bm.verts.remove(g)


def bvh_of(bm):
    """BVH tree of a bmesh (triangulated copy) for `project`."""
    c = bm.copy()
    bmesh.ops.triangulate(c, faces=c.faces)
    t = BVHTree.FromBMesh(c)
    c.free()
    return t


def project(bm, tree, outline, axis='y', side=-1, offset=0.3, depth=0.8, cuts=2, reach=80.0):
    """Decal slab that follows a surface: outline in the view plane ((x, z) for axis 'y' = seen from the front,
    (y, z) for axis 'x' = seen from the side); side=-1 shoots from -axis towards +axis. Each vertex lands on the
    surface of `tree`, `offset` in front of it, and the region is extruded `depth` into the surface, giving a closed
    slab. Layer order = offset (eye white < iris < pupil < glint). cuts=0 keeps few, large facets (stars, emblems).
    Returns False if a vertex missed the surface (outline larger than the target facet)."""
    tmp = bmesh.new()
    vs = [tmp.verts.new((u, 0, z)) if axis == 'y' else tmp.verts.new((0, u, z)) for u, z in outline]
    f = tmp.faces.new(vs)
    bmesh.ops.triangulate(tmp, faces=[f], quad_method='BEAUTY', ngon_method='BEAUTY')
    if cuts:
        bmesh.ops.subdivide_edges(tmp, edges=tmp.edges[:], cuts=cuts, use_grid_fill=True)
    d = (Vector((0, 1, 0)) if axis == 'y' else Vector((1, 0, 0))) * -side
    ok = True
    for v in tmp.verts:
        o = v.co.copy()
        if axis == 'y':
            o.y = -reach * (-side)
        else:
            o.x = -reach * (-side)
        hit = tree.ray_cast(o, d)
        if hit[0] is None:
            ok = False
            continue
        v.co = hit[0] - d * offset
    ext = bmesh.ops.extrude_face_region(tmp, geom=tmp.faces[:])
    for g in ext['geom']:
        if isinstance(g, bmesh.types.BMVert):
            g.co += d * (offset + depth)
    me = bpy.data.meshes.new('_mesh_lib_tmp')
    tmp.to_mesh(me)
    tmp.free()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    return ok


def to_object(name, bm, mat, col, scale=1.0, smooth=False):
    """Scale sheet units to metres once, weld, recalculate normals, flat shading, one material; link into `col`."""
    for v in bm.verts:
        v.co *= scale
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    if mat:
        me.materials.append(bpy.data.materials[mat])
    o = bpy.data.objects.new(name, me)
    col.objects.link(o)
    return o


def retire(names, keep_col='_replaced_forma'):
    """Move replaced parts into a hidden collection excluded from render and export, renamed `<name>_forma`, so a
    rebuilt part can take the old name and the original stays recoverable in the same file."""
    sc = bpy.context.scene
    if keep_col not in bpy.data.collections:
        c = bpy.data.collections.new(keep_col)
        sc.collection.children.link(c)
    c = bpy.data.collections[keep_col]
    c.hide_render = True
    sc.view_layers[0].layer_collection.children[keep_col].exclude = True
    for n in names:
        o = bpy.data.objects.get(n)
        if not o:
            continue
        for uc in list(o.users_collection):
            uc.objects.unlink(o)
        c.objects.link(o)
        o.name = n + '_forma'


def mesh_report(obj):
    """(triangles, zero-area faces, boundary or non-manifold edges, inverted-normal estimate) of a mesh object."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    tris = sum(len(f.verts) - 2 for f in bm.faces)
    zero = sum(1 for f in bm.faces if f.calc_area() < 1e-12)
    nm = sum(1 for e in bm.edges if len(e.link_faces) != 2)
    centre = sum((v.co for v in bm.verts), Vector()) / max(1, len(bm.verts))
    vol = sum((f.calc_center_median() - centre).dot(f.normal) * f.calc_area() for f in bm.faces)
    bm.free()
    return tris, zero, nm, vol < 0
