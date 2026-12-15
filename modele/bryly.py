"""Minimalna biblioteka brył (CSG na drzewach BSP) + eksport STL. Wymaga tylko numpy i scipy."""
import math
import struct
import sys

import numpy as np
from scipy.spatial import cKDTree

sys.setrecursionlimit(20000)
EPS = 1e-5


class Poly:
    __slots__ = ("v", "n", "w")

    def __init__(self, v, n=None, w=None):
        self.v = v
        if n is None:
            n, w = plane(v)
        self.n, self.w = n, w

    def flip(self):
        return Poly(self.v[::-1], (-self.n[0], -self.n[1], -self.n[2]), -self.w)


def plane(v):
    nx = ny = nz = 0.0
    for i in range(len(v)):
        a, b = v[i], v[(i + 1) % len(v)]
        nx += (a[1] - b[1]) * (a[2] + b[2])
        ny += (a[2] - b[2]) * (a[0] + b[0])
        nz += (a[0] - b[0]) * (a[1] + b[1])
    l = math.sqrt(nx * nx + ny * ny + nz * nz)
    n = (nx / l, ny / l, nz / l)
    w = sum(n[0] * p[0] + n[1] * p[1] + n[2] * p[2] for p in v) / len(v)
    return n, w


def split(n, w, poly, cf, cb, f, b):
    t = [n[0] * p[0] + n[1] * p[1] + n[2] * p[2] - w for p in poly.v]
    ty = [1 if x > EPS else (2 if x < -EPS else 0) for x in t]
    kind = 0
    for k in ty:
        kind |= k
    if kind == 0:
        d = n[0] * poly.n[0] + n[1] * poly.n[1] + n[2] * poly.n[2]
        (cf if d > 0 else cb).append(poly)
    elif kind == 1:
        f.append(poly)
    elif kind == 2:
        b.append(poly)
    else:
        fv, bv = [], []
        m = len(poly.v)
        for i in range(m):
            j = (i + 1) % m
            vi, vj = poly.v[i], poly.v[j]
            if ty[i] != 2:
                fv.append(vi)
            if ty[i] != 1:
                bv.append(vi)
            if (ty[i] | ty[j]) == 3:
                s = t[i] / (t[i] - t[j])
                q = tuple(vi[k] + s * (vj[k] - vi[k]) for k in range(3))
                fv.append(q)
                bv.append(q)
        if len(fv) >= 3:
            f.append(Poly(fv, poly.n, poly.w))
        if len(bv) >= 3:
            b.append(Poly(bv, poly.n, poly.w))


class Node:
    """Drzewo BSP używane tylko do klasyfikacji: wnętrze / zewnętrze bryły."""
    __slots__ = ("n", "w", "front", "back")

    def __init__(self, polys):
        self.front = self.back = None
        p = polys[len(polys) // 2]
        self.n, self.w = p.n, p.w
        f, b, skip = [], [], []
        for q in polys:
            split(self.n, self.w, q, skip, skip, f, b)
        if f:
            self.front = Node(f)
        if b:
            self.back = Node(b)

    def clip(self, poly, keep_same):
        """Zwraca fragmenty poza bryłą; nietknięty wielokąt wraca w całości (mniej trójkątów)."""
        same, opp, f, b = [], [], [], []
        split(self.n, self.w, poly, same, opp, f, b)
        (f if keep_same else b).extend(same)
        b.extend(opp)
        whole, out = True, []
        for q in f:
            if self.front:
                r, w = self.front.clip(q, keep_same)
            else:
                r, w = [q], True
            out += r
            whole &= w
        for q in b:
            if self.back:
                r, w = self.back.clip(q, keep_same)
            else:
                r, w = [], False
            out += r
            whole &= w
        return ([poly], True) if whole else (out, False)


def _outside(polys, tree, lo, hi, keep_same):
    out = []
    for p in polys:
        if any(max(q[k] for q in p.v) < lo[k] - 1e-4 or min(q[k] for q in p.v) > hi[k] + 1e-4 for k in range(3)):
            out.append(p)
        else:
            out += tree.clip(p, keep_same)[0]
    return out


class Solid:
    def __init__(self, polys):
        self.p = polys

    def bbox(self):
        a = np.array([v for p in self.p for v in p.v])
        return a.min(0), a.max(0)

    def _apart(self, o):
        a0, a1 = self.bbox()
        b0, b1 = o.bbox()
        return bool(np.any(a1 < b0 - 1e-4) or np.any(b1 < a0 - 1e-4))

    def __add__(self, o):
        if self._apart(o):
            return Solid(self.p + o.p)
        return Solid(_outside(self.p, Node(o.p), *o.bbox(), True)
                     + _outside(o.p, Node(self.p), *self.bbox(), False))

    def __sub__(self, o):
        if self._apart(o):
            return self
        inv = [p.flip() for p in self.p]
        big = (np.full(3, -1e9), np.full(3, 1e9))
        r = _outside(inv, Node(o.p), *o.bbox(), True) + _outside(o.p, Node(inv), *big, False)
        return Solid([p.flip() for p in r])

    def map(self, fn, mirror=False):
        out = []
        for p in self.p:
            v = [tuple(fn(*q)) for q in p.v]
            out.append(Poly(v[::-1] if mirror else v))
        return Solid(out)

    def move(self, x=0, y=0, z=0):
        return self.map(lambda a, b, c: (a + x, b + y, c + z))

    def rotx(self, deg):
        c, s = _cs(deg)
        return self.map(lambda x, y, z: (x, y * c - z * s, y * s + z * c))

    def roty(self, deg):
        c, s = _cs(deg)
        return self.map(lambda x, y, z: (x * c + z * s, y, -x * s + z * c))

    # ---- siatka -----------------------------------------------------------
    def mesh(self):
        """Zamknięta siatka; dobiera tolerancję zszywania, aż nie zostanie żadna otwarta krawędź."""
        best = None
        for tol in (2e-4, 1e-4, 5e-5, 4e-4, 7e-4, 1.5e-3, 2e-3, 3e-3):
            V, T = self._mesh(tol, 1.5 * tol)
            bad = check(V, T)[0]
            if best is None or bad < best[0]:
                best = (bad, V, T)
            if bad == 0:
                break
        return best[1], best[2]

    def _mesh(self, weld, tj):
        """Scala wierzchołki i usuwa T-złącza."""
        pts = np.array([v for p in self.p for v in p.v])
        tree = cKDTree(pts)
        ids = -np.ones(len(pts), int)
        verts = []
        for i in range(len(pts)):
            if ids[i] < 0:
                nb = [j for j in tree.query_ball_point(pts[i], weld) if ids[j] < 0]
                ids[nb] = len(verts)
                verts.append(pts[i])
        verts = np.array(verts)
        k, loops = 0, []
        for p in self.p:
            l = ids[k:k + len(p.v)].tolist()
            k += len(p.v)
            l = [a for i, a in enumerate(l) if a != l[i - 1]]
            if len(set(l)) >= 3:
                loops.append(l)
        cache = {}

        def between(a, b):
            key = (min(a, b), max(a, b))
            if key not in cache:
                A, B = verts[key[0]], verts[key[1]]
                d = B - A
                L = np.linalg.norm(d)
                u = d / L
                r = verts - A
                t = r @ u
                cand = np.where((t > tj) & (t < L - tj))[0]
                if len(cand):
                    off = np.linalg.norm(r[cand] - np.outer(t[cand], u), axis=1)
                    cand = cand[off < tj]
                    cand = cand[np.argsort(t[cand])]
                cache[key] = cand.tolist()
            c = cache[key]
            return c if a < b else c[::-1]

        extra, tris = [], []
        for l in loops:
            full = []
            for i, a in enumerate(l):
                full.append(a)
                full += between(a, l[(i + 1) % len(l)])
            if len(full) == 3:
                tris.append(full)
            else:
                c = len(verts) + len(extra)
                extra.append(verts[l].mean(0))
                for i, a in enumerate(full):
                    tris.append([a, full[(i + 1) % len(full)], c])
        V = np.vstack([verts, np.array(extra)]) if extra else verts
        return V, np.array(tris)


def _cs(deg):
    r = math.radians(deg)
    return round(math.cos(r), 12), round(math.sin(r), 12)


def box(x0, x1, y0, y1, z0, z1):
    return prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)


def prism(pts, z0, z1):
    """Wypukły wielokąt (przeciwnie do zegara) wyciągnięty w Z."""
    a = [(x, y, z0) for x, y in pts]
    b = [(x, y, z1) for x, y in pts]
    n = len(pts)
    r = [Poly(a[::-1]), Poly(b)]
    for i in range(n):
        j = (i + 1) % n
        r.append(Poly([a[i], a[j], b[j], b[i]]))
    return Solid(r)


def xz(pts, y0, y1):
    """Wypukły wielokąt w płaszczyźnie X-Z (przeciwnie do zegara) wyciągnięty w Y."""
    return prism(pts, -y1, -y0).map(lambda x, y, z: (x, -z, y))


def cyl(r, z0, z1, x=0, y=0, n=72, r2=None, rot=0.0):
    r2 = r if r2 is None else r2
    an = [2 * math.pi * (i + 0.5) / n + rot for i in range(n)]
    a = [(x + r * math.cos(t), y + r * math.sin(t), z0) for t in an]
    b = [(x + r2 * math.cos(t), y + r2 * math.sin(t), z1) for t in an]
    ps = [Poly(a[::-1]), Poly(b)]
    for i in range(n):
        j = (i + 1) % n
        ps.append(Poly([a[i], a[j], b[j], b[i]]))
    return Solid(ps)


def cyl_y(r, y0, y1, x, z, n=40):
    return cyl(r, -y1, -y0, x, z, n).map(lambda a, b, c: (a, -c, b))


def hexagon(af, z0, z1, x=0, y=0):
    return cyl(af / math.sqrt(3), z0, z1, x, y, n=6)


def check(V, T):
    e = {}
    for t in T:
        for i in range(3):
            k = (int(t[i]), int(t[(i + 1) % 3]))
            e[k] = e.get(k, 0) + 1
    bad = sum(1 for k, c in e.items() if c != 1 or e.get((k[1], k[0]), 0) != 1)
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    vol = float(np.einsum("ij,ij->i", a, np.cross(b, c)).sum() / 6)
    return bad, vol


def save_stl(path, V, T):
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    n = np.cross(b - a, c - a)
    l = np.linalg.norm(n, axis=1, keepdims=True)
    n = np.divide(n, l, out=np.zeros_like(n), where=l > 0)
    rec = np.zeros(len(T), dtype=[("f", "<f4", (12,)), ("a", "<u2")])
    rec["f"] = np.hstack([n, a, b, c])
    with open(path, "wb") as f:
        f.write(b"mikroskop".ljust(80, b" ") + struct.pack("<I", len(T)))
        f.write(rec.tobytes())
