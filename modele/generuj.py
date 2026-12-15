#!/usr/bin/env python3
"""Generuje pliki STL mikroskopu. Zmień wymiary poniżej i uruchom:  python3 generuj.py
Układ: oś kolumny = (0,0), X do przodu, Z w górę. Oś optyczna w X = ZASIEG."""
import math
import os
import sys

from bryly import box, check, cyl, cyl_y, hexagon, prism, save_stl, xz

# ---------------- wymiary (mm) ------------------------------------------------
PROFIL = 20.0        # bok profilu aluminiowego 2020
LUZ = 0.3            # luz na stronę między profilem a tuleją
ZEWN = 16.0          # połowa zewnętrznego boku tulei
ZASIEG = 120.0       # od osi kolumny do osi optycznej
H_WOZKA = 60.0       # wysokość tulei wózka
H_RAMIENIA = 14.0
KONIEC_RAMIENIA = 94.0
SRUBA_X = -32.0      # oś śruby M5 precyzyjnej regulacji
GWINT_M12 = 11.7     # otwór, w który wkręca się obiektyw M12x0,5
OBUDOWA = 9.6        # kwadratowy otwór na obudowę czujnika OV5647 (ok. 8,5 mm)
PIERSCIEN = 29.0     # promień kołnierza, na którym siedzi lampa (otwór lampy 60 mm)
PAS = 27.5           # promień pasa pod śruby lampy; śruby mogą trafić w dowolne miejsce pasa
PAS_Z = (-11.0, -21.0)   # góra i dół pasa, licząc od góry głowicy
LAMPA_D = 95.0       # średnica zewnętrzna lampy (do dyfuzora)
# ------------------------------------------------------------------------------
W = PROFIL / 2 + LUZ


def tunel(z0, z1):
    return box(-W, W, -W, W, z0, z1)


def sruby_m4(s, zs, strony=(1, -1)):
    """Otwory M4 do nakrętek młoteczkowych w rowku profilu, z pogłębieniem na łeb."""
    for z in zs:
        for k in strony:
            a, b = sorted((k * (W - 1), k * (ZEWN + 1)))
            s = s - cyl_y(2.25, a, b, 0, z)
            a, b = sorted((k * (ZEWN - 1.2), k * (ZEWN + 1)))
            s = s - cyl_y(4.6, a, b, 0, z)
    return s


def stopa():
    s = box(-45, 45, -45, 45, 0, 7) + box(-ZEWN, ZEWN, -ZEWN, ZEWN, 3, 55)
    for k in (1, -1):
        for y0 in (-16, 10):
            p = [(14, 5), (42, 5), (14, 48)]
            if k < 0:
                p = [(-a, b) for a, b in p][::-1]
            s = s + xz(p, y0, y0 + 6)
    s = s - tunel(-1, 60)
    for x in (-36, 36):
        for y in (-36, 36):
            s = s - cyl(2.4, -1, 8, x, y, 40)
            s = s - cyl(2.4, 4.5, 7.01, x, y, 40, r2=4.9)
    return sruby_m4(s, (22, 44))


def kolnierz():
    s = box(-ZEWN, ZEWN, -ZEWN, ZEWN, 0, 20) + box(-42, -14, -11, 11, 0, 12)
    s = s - tunel(-1, 21)
    s = s - cyl(2.8, -1, 13, SRUBA_X, 0, 40) - hexagon(8.25, 7.6, 13, SRUBA_X, 0)
    return sruby_m4(s, (10,))


def wozek():
    zr = H_WOZKA - H_RAMIENIA
    y = ZEWN
    s = box(-ZEWN, ZEWN, -y, y, 0, H_WOZKA)
    s = s + xz([(14, zr), (KONIEC_RAMIENIA, zr), (KONIEC_RAMIENIA, H_WOZKA), (14, H_WOZKA)], -y, y)
    s = s + xz([(14, 4), (17, 4), (58, zr + 1), (14, zr + 1)], -y, y)
    s = s + box(-42, -14, -y, y, 0, 12)
    for x in PI_X:                                   # listwy pod Raspberry Pi Zero
        s = s + box(x - 3.5, x + 3.5, -y, y, H_WOZKA - 1, H_WOZKA + 3.5)
    s = s - tunel(-1, H_WOZKA + 5)
    s = s - cyl(2.7, -1, 13, SRUBA_X, 0, 40)
    for x in PI_X:
        for yy in (-11.5, 11.5):
            s = s - cyl(1.05, H_WOZKA - 9, H_WOZKA + 5, x, yy, 24)
    for yy in (-9, 9):
        s = s - cyl(1.7, zr - 1, H_WOZKA + 1, ZASIEG - 51, yy, 32)
        s = s - cyl(3.4, H_WOZKA - 3.2, H_WOZKA + 1, ZASIEG - 51, yy, 32)
    return sruby_m4(s, (12, 38))


PI_X = (31.5, 89.5)                                  # otwory Pi Zero: rozstaw 58 x 23


def _glowica_baza():
    s = cyl(31, -6, 0) + box(-58, 0, -16, 16, -6, 0)
    g, d = PAS_Z
    f = PIERSCIEN - PAS                              # skosy 45 stopni: druk bez podpór
    rura = cyl(PIERSCIEN, d - f - 3, -5) - cyl(24, d - f - 4, -6)
    pas = (cyl(40, d - f, g + f) - cyl(PIERSCIEN, d - f - 0.5, d - f) - cyl(PAS, d - f - 1, g + f + 1)
           - cyl(PIERSCIEN, d - f, d, r2=PAS) - cyl(PAS, g, g + f, r2=PIERSCIEN))
    s = s + (rura - pas)
    for yy in (-9, 9):
        s = s - cyl(1.7, -7, 1, -51, yy, 32)
    return s


def _plytka_kamery(s):
    """Wybranie 2 mm pod elementy na płytce 25x24 mm i otwory pod wkręty M2 (21 x 12,5 mm)."""
    s = s - box(-9, 14, -7.6, 7.6, -2, 1) - box(3.5, 9.3, -12.2, 12.2, -2, 1)
    s = s - box(-9, -3.5, -12.2, 12.2, -2, 1)
    for x in (0, 12.5):
        for y in (-10.5, 10.5):
            s = s - cyl(0.85, -5.4, 1, x, y, 20)
    return s


def glowica():
    """Głowica główna: kamera OV5647 (płytka 25x24) + tubus z obiektywem M12."""
    s = _glowica_baza()
    gniazdo = cyl(14, -24, -5) + box(-5, 5, 12, 26, -22, -5) + box(-5, 5, -26, -12, -22, -5)
    s = s + gniazdo
    s = s - cyl(10.15, -25, -6)
    o = OBUDOWA / 2
    s = _plytka_kamery(s) - box(-o, o, -o, o, -7, 1)
    s = s - cyl_y(1.35, 9, 22, 0, -16, 24) - cyl_y(3.2, 20, 35, 0, -16, 32)   # M3 blokująca tubus
    return s


def glowica_prosta():
    """Wariant awaryjny: Camera Module 3 bez wymiany obiektywu (ta sama płytka i otwory)."""
    s = _plytka_kamery(_glowica_baza())
    return s - box(-7.2, 7.2, -7.2, 7.2, -7, 1)


def tubus(otwor=GWINT_M12):
    """Drukowany gwintem do stołu. Z=0: koniec od strony czujnika."""
    s = cyl(9.95, 0, 18) + cyl(9.9, 16, 20, r2=13.5) + cyl(13.5, 19.9, 25)
    s = s - cyl(otwor / 2, -1, 7) - cyl(8.3, 6, 26)
    s = s - cyl(otwor / 2 + 0.5, -0.01, 0.8, r2=otwor / 2)
    for i in range(12):
        t = 2 * math.pi * i / 12
        s = s - cyl(1.3, 15, 26, 14.1 * math.cos(t), 14.1 * math.sin(t), 16)
    return s


def dyfuzor():
    """Nakładka rozpraszająca na spód lampy. Druk z białego lub bezbarwnego filamentu."""
    r = LAMPA_D / 2
    s = cyl(r + 2.3, 0, 10, n=120) - cyl(r + 0.7, 0.8, 11, n=120)
    for i in range(6):                               # żeberka dają lekki wcisk
        t = 2 * math.pi * (i + 0.5) / 6
        s = s + cyl(0.8, 0.4, 10, (r + 0.9) * math.cos(t), (r + 0.9) * math.sin(t), 16)
    return s - cyl(27, -1, 2)


def pokretlo():
    s = cyl(13, 0, 12)
    for i in range(10):
        t = 2 * math.pi * i / 10
        s = s - cyl(2, -1, 13, 13.8 * math.cos(t), 13.8 * math.sin(t), 20)
    return s - hexagon(8.2, -1, 3.8) - cyl(2.7, -1, 8, n=32)


CZESCI = {                      # nazwa: (bryła, obrót do druku)
    "1_stopa": (stopa, None),
    "2_kolnierz_regulacji": (kolnierz, None),
    "3_wozek_z_ramieniem": (wozek, lambda s: s.rotx(90)),
    "4_glowica_OV5647_M12": (glowica, lambda s: s.rotx(180)),
    "5_tubus_M12_otwor_11_7": (tubus, None),
    "5b_tubus_M12_otwor_11_85": (lambda: tubus(11.85), None),
    "6_pokretlo": (pokretlo, lambda s: s.rotx(180)),
    "7_dyfuzor_lampy_95mm": (dyfuzor, None),
    "wariant_glowica_CameraModule3": (glowica_prosta, lambda s: s.rotx(180)),
}

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "stl"
    os.makedirs(out, exist_ok=True)
    ok = True
    for nazwa, (fn, obrot) in CZESCI.items():
        s = fn()
        if obrot:
            s = obrot(s)
        lo, hi = s.bbox()
        s = s.move(*(-(lo + hi)[:2] / 2), -lo[2])
        V, T = s.mesh()
        zle, vol = check(V, T)
        ok &= zle == 0
        save_stl(f"{out}/{nazwa}.stl", V, T)
        d = hi - lo
        print(f"{nazwa:34s} {d[0]:6.1f} x {d[1]:6.1f} x {d[2]:5.1f} mm  obj. {vol/1000:6.1f} cm3  "
              f"trojkaty {len(T):6d}  otwarte krawedzie {zle}")
    sys.exit(0 if ok else 1)
