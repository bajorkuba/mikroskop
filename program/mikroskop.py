#!/usr/bin/env python3
"""Mikroskop do lutowania: podgląd z kamery CSI prosto na HDMI (bez pulpitu graficznego).

Klawiatura USB    Przycisk do GND     Działanie
  Z               GPIO5  (pin 29)     następny zoom
  spacja          GPIO6  (pin 31)     zamrożenie / wznowienie obrazu
  S               GPIO13 (pin 33)     zapis zdjęcia (przytrzymanie 3 s = wyłączenie)
  K               GPIO19 (pin 35)     krzyż celowniczy
  F               GPIO26 (pin 37)     autofokus (tylko Camera Module 3)
  O                                   obrót obrazu o 180 stopni (zapamiętywany)
  Q                                   koniec programu
"""
import json
import logging
import queue
import subprocess
import threading
import time
from pathlib import Path

import numpy as np
from libcamera import Transform
from picamera2 import Picamera2, Preview
from PIL import Image

KATALOG = Path.home() / "mikroskop_zdjecia"
USTAWIENIA = Path.home() / ".mikroskop.json"
log = logging.getLogger("mikroskop")

# Dla każdej matrycy: lista (tryb sensora, rozmiar obrazu, kl./s, powiększenie cyfrowe).
# OV5647: pierwszy krok to całe pole widzenia, kolejne czytają środek matrycy piksel w piksel.
TRYBY = {
    "ov5647": [((1296, 972), (1280, 720), 45, 1.0),
               ((1920, 1080), (1920, 1080), 30, 1.0),
               ((1920, 1080), (1920, 1080), 30, 1.5),
               ((1920, 1080), (1920, 1080), 30, 2.0)],
    "imx708": [((2304, 1296), (1920, 1080), 50, z) for z in (1.5, 2.0, 3.0, 4.0)],
}
DOMYSLNE = [(None, (1280, 720), 30, z) for z in (1.0, 1.5, 2.0, 3.0)]


def yuv420_na_rgb(a, w, h):
    """Bufor YUV420 (pełny zakres, BT.601) -> RGB uint8."""
    stride = a.shape[1]
    y = a[:h, :w].astype(np.int32)
    u = a[h:h + h // 4].reshape(h // 2, stride // 2)[:, :w // 2].astype(np.int32) - 128
    v = a[h + h // 4:h + h // 2].reshape(h // 2, stride // 2)[:, :w // 2].astype(np.int32) - 128
    u = u.repeat(2, 0).repeat(2, 1)
    v = v.repeat(2, 0).repeat(2, 1)
    rgb = np.empty((h, w, 3), np.uint8)
    rgb[..., 0] = np.clip(y + ((359 * v) >> 8), 0, 255)
    rgb[..., 1] = np.clip(y - ((88 * u + 183 * v) >> 8), 0, 255)
    rgb[..., 2] = np.clip(y + ((454 * u) >> 8), 0, 255)
    return rgb


def kadr(maks, rozmiar, zoom):
    """Środkowy wycinek matrycy o proporcjach obrazu, pomniejszony `zoom` razy."""
    x, y, w, h = maks
    k = min(w / rozmiar[0], h / rozmiar[1]) / zoom
    cw, ch = int(rozmiar[0] * k) & ~1, int(rozmiar[1] * k) & ~1
    return (x + (w - cw) // 2, y + (h - ch) // 2, cw, ch)


class Mikroskop:
    def __init__(self):
        self.ust = {"krok": 0, "obrot": False}
        try:
            self.ust.update(json.loads(USTAWIENIA.read_text()))
        except (OSError, ValueError):
            pass
        self.krzyz = False
        self.zamrozony = None
        self.cam = Picamera2()
        model = self.cam.camera_properties.get("Model", "")
        self.tryby = TRYBY.get(model.split("_")[0], DOMYSLNE)
        self.ust["krok"] %= len(self.tryby)
        self.skonfigurowany = None
        log.info("kamera: %s", model)

    # ---- obraz -------------------------------------------------------------
    def ustaw(self):
        sensor, rozmiar, fps, zoom = self.tryby[self.ust["krok"]]
        klucz = (sensor, rozmiar, fps, self.ust["obrot"])
        if klucz != self.skonfigurowany:
            if self.skonfigurowany:
                self.cam.stop()
            t = int(1e6 / fps)
            opcje = dict(main={"size": rozmiar, "format": "YUV420"}, buffer_count=4,
                         controls={"FrameDurationLimits": (t, t)},
                         transform=Transform(hflip=self.ust["obrot"], vflip=self.ust["obrot"]))
            if sensor:
                opcje["sensor"] = {"output_size": sensor, "bit_depth": 10}
            self.cam.configure(self.cam.create_preview_configuration(**opcje))
            if not self.skonfigurowany:
                self.cam.start_preview(Preview.DRM, x=0, y=0, width=1920, height=1080)
            self.cam.start()
            self.skonfigurowany = klucz
            if "LensPosition" in self.cam.camera_controls:      # Camera Module 3: ok. 10 cm
                self.cam.set_controls({"AfMode": 0, "LensPosition": 10.0})
        maks = self.cam.camera_properties.get("ScalerCropMaximum")
        if not maks or not maks[2]:                             # starsze wersje picamera2
            maks = self.cam.camera_controls["ScalerCrop"][1]
        self.cam.set_controls({"ScalerCrop": kadr(maks, rozmiar, zoom)})

    def klatka(self):
        w, h = self.cam.camera_configuration()["main"]["size"]
        return yuv420_na_rgb(self.cam.capture_array("main"), w, h)

    def nakladka(self):
        if self.zamrozony is not None:
            h, w = self.zamrozony.shape[:2]
            o = np.full((h, w, 4), 255, np.uint8)
            o[..., :3] = self.zamrozony
            b = max(3, h // 180)                               # żółta ramka = obraz zatrzymany
            for s in (np.s_[:b], np.s_[-b:], np.s_[:, :b], np.s_[:, -b:]):
                o[s] = (255, 200, 0, 255)
        elif self.krzyz:
            h, w = 720, 1280
            o = np.zeros((h, w, 4), np.uint8)
        else:
            self.cam.set_overlay(None)
            return
        if self.krzyz:
            o[h // 2 - 1:h // 2 + 1] = (0, 255, 120, 255)
            o[:, w // 2 - 1:w // 2 + 1] = (0, 255, 120, 255)
        self.cam.set_overlay(o)

    # ---- akcje -------------------------------------------------------------
    def zoom(self):
        self.zamrozony = None
        self.ust["krok"] = (self.ust["krok"] + 1) % len(self.tryby)
        self.ustaw()
        self.nakladka()
        self.zapisz_ustawienia()

    def obrot(self):
        self.zamrozony = None
        self.ust["obrot"] = not self.ust["obrot"]
        self.ustaw()
        self.nakladka()
        self.zapisz_ustawienia()

    def stop_klatka(self):
        self.zamrozony = self.klatka() if self.zamrozony is None else None
        self.nakladka()

    def celownik(self):
        self.krzyz = not self.krzyz
        self.nakladka()

    def zdjecie(self):
        obraz = self.zamrozony if self.zamrozony is not None else self.klatka()
        KATALOG.mkdir(parents=True, exist_ok=True)
        nr = max((int(p.stem[4:]) for p in KATALOG.glob("pcb_*.jpg") if p.stem[4:].isdigit()), default=0)
        plik = KATALOG / f"pcb_{nr + 1:04d}.jpg"
        Image.fromarray(obraz).save(plik, quality=92)
        log.info("zapisano %s", plik)

    def ostrosc(self):
        if "LensPosition" in self.cam.camera_controls:
            self.cam.set_controls({"AfMode": 1, "AfRange": 1, "AfTrigger": 0})   # Auto, Macro, Start

    def wylacz(self):
        subprocess.run(["sudo", "-n", "/usr/sbin/poweroff"], check=False)
        raise SystemExit

    def zapisz_ustawienia(self):
        USTAWIENIA.write_text(json.dumps(self.ust))


# ---- wejścia -----------------------------------------------------------------
KLAWISZE = {"KEY_Z": "zoom", "KEY_SPACE": "stop_klatka", "KEY_S": "zdjecie", "KEY_K": "celownik",
            "KEY_F": "ostrosc", "KEY_O": "obrot", "KEY_Q": "koniec"}
PRZYCISKI = {5: "zoom", 6: "stop_klatka", 19: "celownik", 26: "ostrosc"}
PIN_ZDJECIE = 13


def klawiatura(q):
    """Czyta wszystkie klawiatury USB; działa też po podłączeniu w trakcie pracy."""
    try:
        import evdev
    except ImportError:
        log.warning("brak python3-evdev, klawiatura nieaktywna")
        return
    otwarte = set()

    def czytaj(dev):
        try:
            for e in dev.read_loop():
                if e.type == evdev.ecodes.EV_KEY and e.value == 1:
                    nazwa = evdev.ecodes.KEY.get(e.code)
                    for n in (nazwa if isinstance(nazwa, (list, tuple)) else [nazwa]):
                        if n in KLAWISZE:
                            q.put(KLAWISZE[n])
        except OSError:
            pass                                                # odłączona
        finally:
            otwarte.discard(dev.path)

    while True:
        for sciezka in evdev.list_devices():
            if sciezka not in otwarte:
                try:
                    dev = evdev.InputDevice(sciezka)
                    if evdev.ecodes.EV_KEY in dev.capabilities():
                        otwarte.add(sciezka)
                        threading.Thread(target=czytaj, args=(dev,), daemon=True).start()
                except OSError:
                    pass
        time.sleep(3)


def przyciski(q):
    try:
        from gpiozero import Button
    except ImportError:
        log.warning("brak gpiozero, przyciski nieaktywne")
        return []
    lista = []
    try:
        for pin, akcja in PRZYCISKI.items():
            b = Button(pin, bounce_time=0.05)
            b.when_pressed = lambda a=akcja: q.put(a)
            lista.append(b)
        b = Button(PIN_ZDJECIE, bounce_time=0.05, hold_time=3)
        b.when_held = lambda: q.put("wylacz")
        b.when_released = lambda: q.put("zdjecie")
        lista.append(b)
    except Exception as e:                                      # brak GPIO nie może zatrzymać podglądu
        log.warning("przyciski nieaktywne: %s", e)
    return lista


def main():
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    m = Mikroskop()
    m.ustaw()
    q = queue.Queue()
    threading.Thread(target=klawiatura, args=(q,), daemon=True).start()
    trzymaj = przyciski(q)                                      # referencja utrzymuje przyciski
    try:
        while True:
            akcja = q.get()
            if akcja == "koniec":
                break
            try:
                getattr(m, akcja)()
            except (OSError, ValueError) as e:
                log.error("%s: %s", akcja, e)
    except KeyboardInterrupt:
        pass
    finally:
        del trzymaj
        m.cam.stop_preview()
        m.cam.stop()


if __name__ == "__main__":
    main()
