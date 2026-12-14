"""Part Design helpers (FreeCAD 1.x): parts made like by hand. Sketches drawn and dimensioned like a person would
(fully constrained, named dimensions in mm), then Pad, Pocket, Mirrored, Subtractive Pipe and text (ShapeString +
Pocket). Part of the freecad-design skill; copy it next to the build script (or put its folder on sys.path).

Coordinates: the builder may work in any "world" frame (e.g. an assembly / PCB frame). set_origin(p) before
building a part makes the world point p the part's origin: every sketch is placed and dimensioned relative to it,
so the part starts from the origin (e.g. back end X = 0, centre line Y = 0, bottom face Z = 0). The assembly puts
the part back in place with a link Placement = p. Without set_origin the world origin is the part origin.
Sketch dimensions are named and given in real mm. On the origin planes the sketch axes are the part's axes:
XY sketch -> x, y; XZ sketch -> x, z; YZ sketch -> y, z (the sketch sits at the given offset along the third axis).
Names: rectangle x0 / y0 (corner) + length_x / width_y / height_z, circle centre_x / centre_y + diameter, rounded
rectangle + radius, outline corners p<i>_x / p<i>_z + arc radii r<i>. A negative value is shown as a positive
dimension with "_neg" in its name (y0_neg = 9.15 means Y -9.15).
Feature directions are global vectors (Z = up): pad(body, "Plate", sk, 3, Z), pocket(..., direction=-Z, through=True).
"""
import math

import FreeCAD as App
import Part
import Sketcher
from FreeCAD import Vector as V

PLANES = {"XY": ("XY_Plane", V(1, 0, 0), V(0, 1, 0), "xy", 2),
          "XZ": ("XZ_Plane", V(1, 0, 0), V(0, 0, 1), "xz", 1),
          "YZ": ("YZ_Plane", V(0, 1, 0), V(0, 0, 1), "yz", 0)}
ORIGIN = V(0, 0, 0)                                    # part origin in world coordinates (set_origin)


def set_origin(p):
    """Make the world point p the origin of the parts built from now on."""
    global ORIGIN
    ORIGIN = V(p)


SIZE = {"x": "length_x", "y": "width_y", "z": "height_z", "u": "size_u", "v": "size_v"}


def origin_feature(body, role):
    for f in body.Origin.OriginFeatures:
        if getattr(f, "Role", "") == role:
            return f
    raise RuntimeError(f"no {role} in the body origin")


def _ang(p, c):
    return math.atan2(p[1] - c[1], p[0] - c[0])


def _r(x):
    """Dimension value: full precision (rounding to 0.0001 left faces 0.00004 apart that must coincide, and OCC
    booleans fail on such near-coincident faces); FreeCAD shows it rounded."""
    return round(x, 9)


def plane_frame(body, plane="XY", at=0.0, custom=None):
    """Plane in a Body, given in world coordinates (see Sketch). Returns (support, attachment offset, normal,
    (ou, ov) = what to subtract from world sketch coordinates, global placement, axis names)."""
    S = V(ORIGIN)
    if custom is None:
        role, U, W, ax, k = PLANES[plane]
        o = [0.0, 0.0, 0.0]
        o[k] = at
        og = V(*o)                                     # plane origin, world coordinates
        ol = V(og) - S                                 # ... in part coordinates: on the plane, over the part origin
        ol = V(*[ol[i] if i == k else 0.0 for i in range(3)])
        ou, ov = S.dot(U), S.dot(W)
    else:
        role, ax = "XY_Plane", "uv"
        og, U, W = custom
        og = V(og)
        ol, ou, ov = og - S, 0.0, 0.0                  # tilted plane: coordinates from its own origin
    U, W = V(U).normalize(), V(W).normalize()
    N = U.cross(W)
    rot = App.Rotation(U, W, N, "ZXY")
    sup = origin_feature(body, role)
    off = sup.Placement.inverse().multiply(App.Placement(ol, rot))
    return sup, off, N, (ou, ov), App.Placement(og, rot), ax


class Sketch:
    """Sketch in a Body. plane "XY" / "XZ" / "YZ" at offset `at` (global Z / Y / X of the plane), or
    custom = (origin, U, W): tilted plane through origin with sketch axes U, W (global vectors; attached to XY_Plane
    with that placement as offset)."""

    def __init__(self, body, name, plane="XY", at=0.0, custom=None):
        self.body, self.names = body, set()
        sk = self.sk = body.newObject("Sketcher::SketchObject", name)
        sup, off, self.normal, (self.ou, self.ov), place, self.ax = plane_frame(body, plane, at, custom)
        sk.AttachmentSupport = [(sup, "")]
        sk.MapMode = "FlatFace"
        sk.AttachmentOffset = off
        self.inv = place.inverse()                     # world point -> world sketch coordinates (local())
        self.un, self.vn = self.ax[0], self.ax[1]

    # the public drawing methods take world sketch coordinates; P / U / W turn them into part sketch coordinates
    def P(self, p):
        return (p[0] - self.ou, p[1] - self.ov)

    def U(self, u):
        return u - self.ou

    def W(self, v):
        return v - self.ov

    # ---------------------------------------------------------------- constraints
    def _name(self, n):
        base, k = n, 2
        while n in self.names:
            n, k = f"{base}_{k}", k + 1
        self.names.add(n)
        return n

    def _named(self, c, name):
        i = self.sk.addConstraint(c)
        self.sk.renameConstraint(i, self._name(name))
        return i

    def _pin1(self, g, p, val, axis, name):
        """Point (g, p) at sketch coordinate val on axis 0 (u, DistanceX) or 1 (v, DistanceY) from the origin."""
        kind = "DistanceX" if axis == 0 else "DistanceY"
        if abs(val) < 1e-7:                                # on the axis (a zero distance is not allowed)
            self.sk.addConstraint(Sketcher.Constraint("PointOnObject", g, p, -2 if axis == 0 else -1))
        elif val > 0:
            self._named(Sketcher.Constraint(kind, -1, 1, g, p, _r(val)), name)
        else:                                              # shown positive: name_neg
            self._named(Sketcher.Constraint(kind, g, p, -1, 1, _r(-val)), name + "_neg")

    def pin(self, g, p, u, v, nu, nv):
        self._pin1(g, p, u, 0, nu)
        self._pin1(g, p, v, 1, nv)

    # ---------------------------------------------------------------- geometry
    def line(self, a, b, constr=False):
        return self.sk.addGeometry(Part.LineSegment(V(a[0], a[1], 0), V(b[0], b[1], 0)), constr)

    def arc(self, c, r, a0, a1):
        """Counter-clockwise arc from angle a0 to a1 (rad): point 1 at a0, point 2 at a1, point 3 = centre."""
        while a1 <= a0:
            a1 += 2 * math.pi
        return self.sk.addGeometry(Part.ArcOfCircle(Part.Circle(V(c[0], c[1], 0), V(0, 0, 1), r), a0, a1), False)

    def rect(self, u0, u1, v0, v1, tag=""):
        """Rectangle: corner <tag><u>0 / <tag><v>0 + length / width / height."""
        return self._rect(self.U(u0), self.U(u1), self.W(v0), self.W(v1), tag)

    def _rect(self, u0, u1, v0, v1, tag=""):
        u0, u1 = sorted((u0, u1))
        v0, v1 = sorted((v0, v1))
        p = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        ln = [self.line(p[i], p[(i + 1) % 4]) for i in range(4)]
        self.sk.addConstraint([Sketcher.Constraint("Coincident", ln[i], 2, ln[(i + 1) % 4], 1) for i in range(4)] +
                              [Sketcher.Constraint("Horizontal", ln[0]), Sketcher.Constraint("Horizontal", ln[2]),
                               Sketcher.Constraint("Vertical", ln[1]), Sketcher.Constraint("Vertical", ln[3])])
        self.pin(ln[0], 1, u0, v0, f"{tag}{self.un}0", f"{tag}{self.vn}0")
        self._named(Sketcher.Constraint("DistanceX", ln[0], 1, ln[0], 2, _r(u1 - u0)), f"{tag}{SIZE[self.un]}")
        self._named(Sketcher.Constraint("DistanceY", ln[1], 1, ln[1], 2, _r(v1 - v0)), f"{tag}{SIZE[self.vn]}")
        return ln

    def rrect(self, u0, u1, v0, v1, r, tag=""):
        """Rectangle with rounded corners (tangent arcs, all radius r): corner + sizes as rect(), + <tag>radius."""
        u0, u1, v0, v1 = self.U(u0), self.U(u1), self.W(v0), self.W(v1)
        u0, u1 = sorted((u0, u1))
        v0, v1 = sorted((v0, v1))
        r = min(r, (u1 - u0) / 2 - 0.01, (v1 - v0) / 2 - 0.01)
        if r <= 0.01:
            return self._rect(u0, u1, v0, v1, tag)
        b = self.line((u0 + r, v0), (u1 - r, v0))
        rt = self.line((u1, v0 + r), (u1, v1 - r))
        t = self.line((u1 - r, v1), (u0 + r, v1))
        lf = self.line((u0, v1 - r), (u0, v0 + r))
        h = math.pi / 2
        br = self.arc((u1 - r, v0 + r), r, 3 * h, 4 * h)
        tr = self.arc((u1 - r, v1 - r), r, 0, h)
        tl = self.arc((u0 + r, v1 - r), r, h, 2 * h)
        bl = self.arc((u0 + r, v0 + r), r, 2 * h, 3 * h)
        T = lambda g1, p1, g2, p2: Sketcher.Constraint("Tangent", g1, p1, g2, p2)
        self.sk.addConstraint([T(b, 2, br, 1), T(br, 2, rt, 1), T(rt, 2, tr, 1), T(tr, 2, t, 1), T(t, 2, tl, 1),
                               T(tl, 2, lf, 1), T(lf, 2, bl, 1), T(bl, 2, b, 1),
                               Sketcher.Constraint("Horizontal", b), Sketcher.Constraint("Horizontal", t),
                               Sketcher.Constraint("Vertical", rt), Sketcher.Constraint("Vertical", lf),
                               Sketcher.Constraint("Equal", br, tr), Sketcher.Constraint("Equal", br, tl),
                               Sketcher.Constraint("Equal", br, bl)])
        self._named(Sketcher.Constraint("Radius", br, _r(r)), f"{tag}radius")
        self._pin1(lf, 1, u0, 0, f"{tag}{self.un}0")
        self._pin1(b, 1, v0, 1, f"{tag}{self.vn}0")
        self._named(Sketcher.Constraint("DistanceX", lf, 1, rt, 1, _r(u1 - u0)), f"{tag}{SIZE[self.un]}")
        self._named(Sketcher.Constraint("DistanceY", b, 1, t, 1, _r(v1 - v0)), f"{tag}{SIZE[self.vn]}")

    def circle(self, cu, cv, d, tag=""):
        cu, cv = self.P((cu, cv))
        g = self.sk.addGeometry(Part.Circle(V(cu, cv, 0), V(0, 0, 1), d / 2), False)
        self._named(Sketcher.Constraint("Diameter", g, _r(d)), f"{tag}diameter")
        self.pin(g, 3, cu, cv, f"{tag}centre_{self.un}", f"{tag}centre_{self.vn}")
        return g

    def loop(self, segs, tag=""):
        """Closed outline. segs: (u, v) = straight line from the previous point, or ((u, v), (cu, cv), ccw) = arc
        from the previous point around centre (cu, cv). The first segment starts at the last point. Dimensions:
        every corner <tag>p<i>_<u>/<v> and every arc radius <tag>r<i>."""
        segs = [self.P(s) if isinstance(s[0], (int, float)) else (self.P(s[0]), self.P(s[1]), s[2]) for s in segs]
        pts = [s if isinstance(s[0], (int, float)) else s[0] for s in segs]
        geo = []                                           # (geometry, point at the segment start, at its end)
        for i, s in enumerate(segs):
            a = pts[i - 1]
            if isinstance(s[0], (int, float)):
                geo.append((self.line(a, s), 1, 2, None))
            else:
                b, c, ccw = s
                r = math.hypot(a[0] - c[0], a[1] - c[1])
                if ccw:
                    geo.append((self.arc(c, r, _ang(a, c), _ang(b, c)), 1, 2, r))
                else:
                    geo.append((self.arc(c, r, _ang(b, c), _ang(a, c)), 2, 1, r))
        n = len(geo)
        self.sk.addConstraint([Sketcher.Constraint("Coincident", geo[i][0], geo[i][2], geo[(i + 1) % n][0],
                                                   geo[(i + 1) % n][1]) for i in range(n)])
        for i, (g, _, pe, r) in enumerate(geo):
            self.pin(g, pe, pts[i][0], pts[i][1], f"{tag}p{i}_{self.un}", f"{tag}p{i}_{self.vn}")
            if r is not None:
                self._named(Sketcher.Constraint("Radius", g, _r(r)), f"{tag}r{i}")
        return [g for g, *_ in geo]

    def polygon(self, pts, tag=""):
        return self.loop([tuple(p) for p in pts], tag)

    def face(self, shape, tag=""):
        """Draw the flat faces of shape (global coordinates, in this sketch's plane): outlines + holes (islands)."""
        faces = shape.Faces
        for j, face in enumerate(faces):
            ft = f"{tag}area{j + 1}_" if len(faces) > 1 else tag
            for i, item in enumerate(face_loops(face, self.local)):
                t = f"{ft}{'outline' if i == 0 else f'island{i}'}_"
                if item[0] == "circle":
                    self.circle(*item[1], item[2], t)
                else:
                    self.loop(item[1], t)

    def local(self, p):
        """Casing point -> world sketch coordinates (u, v) (the drawing methods take these)."""
        q = self.inv.multVec(V(p))
        return (q.x, q.y)

    def tombstone(self, cu, cv, r, v0, tag=""):
        """Upright rectangle with a half-round top touching both sides (hinge ear): width 2r centred on cu, from v0
        up to the round's centre cv. Dimensions: <tag>centre_<u> / <v>, <tag>radius, <tag><v>0 (bottom)."""
        cu, cv, v0 = self.U(cu), self.W(cv), self.W(v0)
        b = self.line((cu - r, v0), (cu + r, v0))
        rt = self.line((cu + r, v0), (cu + r, cv))
        A = self.arc((cu, cv), r, 0.0, math.pi)
        lf = self.line((cu - r, cv), (cu - r, v0))
        C = Sketcher.Constraint
        self.sk.addConstraint([C("Coincident", b, 2, rt, 1), C("Tangent", rt, 2, A, 1), C("Tangent", A, 2, lf, 1),
                               C("Coincident", lf, 2, b, 1), C("Horizontal", b), C("Vertical", rt),
                               C("Vertical", lf)])
        self._named(C("Radius", A, _r(r)), f"{tag}radius")
        self.pin(A, 3, cu, cv, f"{tag}centre_{self.un}", f"{tag}centre_{self.vn}")
        self._pin1(b, 1, v0, 1, f"{tag}{self.vn}0")

    def round_top_slot(self, cu, w, z0, z1, tag=""):
        """Channel cross-section: flat floor, straight walls, half-round top touching both walls (radius = width / 2).
        Dimensions: <tag>width, <tag>floor_<v>, <tag>top_<v>, <tag>centre_<u>."""
        cu, z0, z1 = self.U(cu), self.W(z0), self.W(z1)
        hs = w / 2
        zc = z1 - hs
        L0 = self.line((cu - hs, z0), (cu + hs, z0))
        L1 = self.line((cu + hs, z0), (cu + hs, zc))
        A = self.arc((cu, zc), hs, 0.0, math.pi)
        L2 = self.line((cu - hs, zc), (cu - hs, z0))
        Lc = self.line((cu, zc), (cu, z1), True)            # construction: centre -> crown
        C = Sketcher.Constraint
        self.sk.addConstraint([C("Coincident", L0, 2, L1, 1), C("Tangent", L1, 2, A, 1), C("Tangent", A, 2, L2, 1),
                               C("Coincident", L2, 2, L0, 1), C("Horizontal", L0), C("Vertical", L1),
                               C("Vertical", L2), C("Coincident", Lc, 1, A, 3), C("Vertical", Lc),
                               C("PointOnObject", Lc, 2, A)])
        self._named(C("DistanceX", L0, 1, L0, 2, _r(w)), f"{tag}width")
        self._pin1(L0, 1, z0, 1, f"{tag}floor_{self.vn}")
        self._pin1(Lc, 2, z1, 1, f"{tag}top_{self.vn}")
        self._pin1(A, 3, cu, 0, f"{tag}centre_{self.un}")

    def bend_path(self, p0, corner, r, p1, first="vertical"):
        """Open path for a pipe: straight -> tangent arc (radius r) round `corner` -> straight to p1 (sketch coords).
        first = "vertical" (riser) or "horizontal". Dimensions: start point, bend radius, the straight's height /
        the end point, and the end line's angle."""
        p0, corner, p1 = self.P(p0), self.P(corner), self.P(p1)
        P0, Pc, P1 = V(*p0, 0), V(*corner, 0), V(*p1, 0)
        u, v = (Pc - P0).normalize(), (P1 - Pc).normalize()
        th = math.acos(max(-1.0, min(1.0, u.dot(v))))
        tl = r * math.tan(th / 2)
        w = (v - u).normalize()
        c = Pc + w * (r / math.cos(th / 2))
        a, b = Pc - u * tl, Pc + v * tl
        L0 = self.line(p0, (a.x, a.y))
        ccw = u.x * v.y - u.y * v.x > 0                    # left turn
        aa, ab = _ang((a.x, a.y), (c.x, c.y)), _ang((b.x, b.y), (c.x, c.y))
        A = self.arc((c.x, c.y), r, aa, ab) if ccw else self.arc((c.x, c.y), r, ab, aa)
        pa, pb = (1, 2) if ccw else (2, 1)                 # arc point at a, at b
        L1 = self.line((b.x, b.y), p1)
        C = Sketcher.Constraint
        self.sk.addConstraint([C("Tangent", L0, 2, A, pa), C("Tangent", A, pb, L1, 1)])
        self._named(C("Radius", A, _r(r)), "bend_radius")
        self.pin(L0, 1, p0[0], p0[1], f"start_{self.un}", f"start_{self.vn}")
        if first == "vertical":                            # riser: up, then the straight at the duct height
            self.sk.addConstraint([C("Vertical", L0), C("Horizontal", L1)])
            self._pin1(L1, 1, b.y, 1, f"duct_{self.vn}")
            self._pin1(L1, 2, p1[0], 0, f"end_{self.un}")
        else:                                              # straight on, then the drop to the end point
            self.sk.addConstraint(C("Horizontal", L0))
            self.pin(L1, 2, p1[0], p1[1], f"end_{self.un}", f"end_{self.vn}")
            self._named(C("Angle", L1, math.atan2(p1[1] - b.y, p1[0] - b.x)), "drop_angle")
        return [L0, A, L1]

    def check(self):
        """(solved, fully constrained) after a recompute."""
        return self.sk.solve() == 0, bool(getattr(self.sk, "FullyConstrained", False))


# ---------------------------------------------------------------- features
def extrude(body, kind, name, sk, length=None, direction=None, symmetric=False, through=False, taper=0.0):
    """Pad (kind "Pad") or Pocket ("Pocket") of a Sketch: `length` along the global vector `direction` (sign only),
    symmetric = both sides of the sketch plane (length = total), through = Through all. taper (deg): side walls
    tilted; for a Pocket a NEGATIVE taper narrows it with depth (45 deg chamfer / countersink / lead-in = -45)."""
    f = body.newObject(f"PartDesign::{kind}", name)
    f.Profile = sk.sk
    if through:
        f.Type = "ThroughAll"
    else:
        f.Type = "Length"
        f.Length = _r(length)
    if symmetric:
        f.SideType = "Symmetric"
    else:
        s = sk.normal.dot(V(direction))
        f.Reversed = (s < 0) if kind == "Pad" else (s > 0)   # Pad goes along the sketch normal, Pocket against it
    if taper:
        f.TaperAngle = taper
    f.Refine = True
    body.Tip = f                                       # the next feature goes after this one
    return f


def pad(body, name, sk, length=None, direction=None, symmetric=False, taper=0.0):
    return extrude(body, "Pad", name, sk, length, direction, symmetric, taper=taper)


def pocket(body, name, sk, length=None, direction=None, symmetric=False, through=False, taper=0.0):
    return extrude(body, "Pocket", name, sk, length, direction, symmetric, through, taper)


def text_pocket(body, name, text, font, size, plane, at, cu, cv, depth, direction):
    """Engraved text: a ShapeString (Draft; double-click to change the words) in the Body, centred on (cu, cv)
    (world sketch coordinates) of the plane, pocketed `depth` along the global vector `direction`. Letters as
    a CAD engraving: no scaling to the cap height, bounding box centred."""
    import Draft
    sup, off, N, (ou, ov), _, _ = plane_frame(body, plane, at)
    ss = Draft.make_shapestring(text, font, size)
    ss.Label = f"{name}_text"
    ss.ScaleToSize = False
    ss.Justification = "Middle-Center"
    ss.JustificationReference = "Shape Height"
    body.addObject(ss)
    ss.AttachmentSupport = [(sup, "")]
    ss.MapMode = "FlatFace"
    ss.AttachmentOffset = off.multiply(App.Placement(V(_r(cu - ou), _r(cv - ov), 0), App.Rotation()))
    f = body.newObject("PartDesign::Pocket", name)
    f.Profile = ss
    f.Type = "Length"
    f.Length = _r(depth)
    f.Reversed = N.dot(V(direction)) > 0
    f.Refine = True
    body.Tip = f
    return f


def mirror(body, name, feats):
    """Mirror features across the XZ plane (Y -> -Y)."""
    m = body.newObject("PartDesign::Mirrored", name)
    m.Originals = feats
    m.MirrorPlane = (origin_feature(body, "XZ_Plane"), [""])
    m.Refine = True
    body.Tip = m                                       # (newObject does not make a Mirrored the Tip)
    return m


def sub_pipe(body, name, profile, spine, edges):
    """Subtractive Pipe: profile sketch swept along the spine sketch edges (geometry indices)."""
    p = body.newObject("PartDesign::SubtractivePipe", name)
    p.Profile = profile.sk
    p.Spine = (spine.sk, [f"Edge{i + 1}" for i in edges])
    p.Mode = "Standard"
    p.Transition = "Transformed"
    p.Refine = True
    body.Tip = p
    return p


def face_loops(face, to2d):
    """Outline loops of a flat face for Sketch.loop() / Sketch.circle(): [("loop", segs) | ("circle", (u, v), d)],
    outer wire first, holes after. to2d maps a global point to sketch coordinates."""
    out = []
    wires = [face.OuterWire] + [w for w in face.Wires if not w.isSame(face.OuterWire)]
    for w in wires:
        edges, verts = w.OrderedEdges, w.OrderedVertexes
        if len(edges) == 1 and "Circle" in edges[0].Curve.TypeId:
            c = edges[0].Curve
            out.append(("circle", to2d(c.Center), 2 * c.Radius))
            continue
        n, segs = len(edges), []
        for i, e in enumerate(edges):
            a, b = to2d(verts[i].Point), to2d(verts[(i + 1) % n].Point)
            if "Circle" in e.Curve.TypeId:
                c = to2d(e.Curve.Center)
                m = to2d(e.valueAt((e.FirstParameter + e.LastParameter) / 2))
                cross = (a[0] - c[0]) * (m[1] - c[1]) - (a[1] - c[1]) * (m[0] - c[0])
                segs.append((b, c, cross > 0))
            else:
                segs.append(b)
        out.append(("loop", segs))
    return out


def offset_hull(points, R, min_turn_deg=1.0):
    """Outline of the convex hull of points grown by R (lines + arcs round the hull corners), as loop() segments.
    Hull corners turning less than min_turn_deg are dropped (tiny arcs)."""
    pts = sorted(set((round(x, 6), round(y, 6)) for x, y in points))

    def half(seq):
        h = []
        for q in seq:
            while len(h) >= 2 and ((h[-1][0] - h[-2][0]) * (q[1] - h[-2][1])
                                   - (h[-1][1] - h[-2][1]) * (q[0] - h[-2][0])) <= 0:
                h.pop()
            h.append(q)
        return h[:-1]
    hull = half(pts) + half(pts[::-1])                     # counter-clockwise
    changed = True
    while changed and len(hull) > 3:
        changed = False
        for i in range(len(hull)):
            a, b, c = hull[i - 1], hull[i], hull[(i + 1) % len(hull)]
            t1, t2 = math.atan2(b[1] - a[1], b[0] - a[0]), math.atan2(c[1] - b[1], c[0] - b[0])
            turn = abs((t2 - t1 + math.pi) % (2 * math.pi) - math.pi)
            if math.degrees(turn) < min_turn_deg:
                hull.pop(i)
                changed = True
                break
    m = len(hull)
    nrm = []
    for i in range(m):                                     # outward normal of edge i (hull[i] -> hull[i+1])
        a, b = hull[i], hull[(i + 1) % m]
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        nrm.append(((b[1] - a[1]) / L, -(b[0] - a[0]) / L))
    segs = []
    for i in range(m):
        h1, n0, n1 = hull[(i + 1) % m], nrm[i], nrm[(i + 1) % m]
        segs.append((h1[0] + R * n0[0], h1[1] + R * n0[1]))                       # straight side
        segs.append(((h1[0] + R * n1[0], h1[1] + R * n1[1]), h1, True))          # round corner
    return segs, hull


# ---------------------------------------------------------------- checks
def check_body(body, ref=None, org=None, fuzzy=1e-4):
    """Checks for a finished part (after doc.recompute()): every sketch solved + fully constrained, no feature in
    error, one valid solid, the part starts from the origin (X min = Z min = 0 in its own frame), and with ref (a
    shape in world coordinates; org = the part's origin point there) the volume extra / missing against it.
    Returns a dict; "ok" = all pass except the reference difference, which is reported for you to judge."""
    sketches = [o for o in body.Group if o.TypeId == "Sketcher::SketchObject"]
    loose = [o.Name for o in sketches if not (o.solve() == 0 and getattr(o, "FullyConstrained", False))]
    errors = [f"{o.Name}: {o.State}" for o in body.Group if hasattr(o, "State")
              and any(x in ("Invalid", "Error") for x in o.State)]
    feats = [o.Name for o in body.Group if o.TypeId.startswith("PartDesign::") and o.TypeId != "PartDesign::Body"]
    sh = body.Shape
    r = {"features": feats, "sketches": len(sketches), "not_fully_constrained": loose, "feature_errors": errors,
         "valid": (not sh.isNull()) and sh.isValid(), "solids": 0 if sh.isNull() else len(sh.Solids)}
    if not sh.isNull():
        bb = sh.optimalBoundingBox(False, False)
        r["volume_mm3"] = round(sh.Volume, 3)
        r["bbox"] = [round(v, 4) for v in (bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMin, bb.ZMax)]
        r["starts_at_origin"] = abs(bb.XMin) < 1e-6 and abs(bb.ZMin) < 1e-6
        if ref is not None:
            w = sh.copy()
            if org is not None:
                w.translate(V(org))                    # part frame -> world
            a = w.Solids[0] if len(w.Solids) == 1 else w
            b = ref.Solids[0] if len(ref.Solids) == 1 else ref
            r["extra_mm3"] = round(a.cut(b, fuzzy).Volume, 3)       # fuzzy: faces of both coincide almost
            r["missing_mm3"] = round(b.cut(a, fuzzy).Volume, 3)     # everywhere (exact booleans can fail)
    r["ok"] = (not loose and not errors and r["valid"] and r["solids"] == 1 and r.get("starts_at_origin", False))
    return r


# ---------------------------------------------------------------- document look
def start_gui():
    """Start FreeCAD's GUI offscreen (no window): view settings (visibility, colours) live in the GUI layer, so only
    with it the saved file opens with the Part Design look. Call it first in the script. Returns FreeCADGui or None.
    If it started, end the script with os._exit(0), or the offscreen GUI keeps the process alive."""
    import os
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    try:
        import FreeCADGui
        FreeCADGui.showMainWindow()
        return FreeCADGui
    except Exception:
        return None


def style(body, rgb=(0.8, 0.8, 0.8), transparency=0):
    """Part Design look: the Body shows its Tip only (sketches and earlier features hidden), in colour rgb (0..1)."""
    for o in body.Document.Objects:
        vo = getattr(o, "ViewObject", None)
        if vo is None:
            continue
        if hasattr(vo, "ShapeColor") and o in (body, body.Tip):
            try:
                vo.ShapeColor, vo.Transparency = tuple(rgb), transparency
            except Exception:
                pass
        if o in body.Group or o is body:
            vo.Visibility = o in (body, body.Tip)
