# Mikroskop do lutowania

Raspberry Pi Zero W, kamera OV5647 i obiektyw M12 16 mm dają obraz prosto na monitor HDMI. Pod obiektywem zostaje 15–20 cm miejsca na lutownicę. Części kosztują ok. 365 zł, a bez karty i zasilacza ok. 315 zł.

> **Prototyp.** Projekt jest sprawdzony na modelu 3D i z symulowaną kamerą. Nikt go jeszcze nie zbudował, więc zmierz lampę po odbiorze, wydrukuj najpierw głowicę i tubus, a kamerę i lampę przymierz przed resztą druku.

![Złożony mikroskop z opisanymi częściami](obrazy/zlozenie.jpg)

## Zawartość repo

| Folder | Co zawiera |
| --- | --- |
| `stl/` | Pliki do druku 3D, ułożone na stole |
| `program/` | Podgląd na HDMI i instalator na Raspberry Pi |
| `modele/` | Źródła modeli w Pythonie, do zmiany wymiarów |
| `obrazy/` | Rysunki do instrukcji |

## Lista zakupów

Ceny z 15.12.2026, bez wysyłki. „ok.” oznacza szacunek, a nie cenę z konkretnej oferty.

| Część | Cena | Gdzie / uwagi |
| --- | --- | --- |
| Raspberry Pi Zero W (lub WH) | 109 zł | [Allegro, Kamami](https://allegro.pl/kategoria/mikrokomputery-254498?string=raspberry+pi+zero+w+2) |
| Kamera OV5647 5 Mpx, płytka 25 × 24 mm | 26 zł | [Allegro](https://allegro.pl/produkt/kamera-5mp-ov5647-do-raspberry-pi-c9687fd9-52dd-40b8-9fc5-c1fc4eb59c1f) albo [ArduCAM B0033C w Kamami](https://kamami.pl/kamery/586888-arducam-for-raspberry-pi-camera-modul-z-kamera-5mp-ov5647-dla-raspberry-pi-obudowa-b0033c-5906623403875.html). Weź dwie, bo łatwo uszkodzić jedną przy zdejmowaniu soczewki |
| Obiektyw M12 × 0,5, ogniskowa 16 mm | 29 zł | [sklep-elektronik.pl](https://sklep-elektronik.pl/monitoring-telewizja-dozorowa/obiektyw-mini-do-przetwornika1-3-16mm-na-gwint-m12.html) albo ArduCam M2016ZH01 w Kamami (ok. 39 zł) |
| Taśma kamery do Pi Zero, 22 na 15 pinów, 15–30 cm | ok. 10 zł | [Kamami](https://kamami.pl/en/ffc-fpc-cables/572700-wsh-rpi-zero-v13-camera-cable-30cm-5906623439423.html). Zwykła taśma z kamery nie pasuje do Zero |
| Lampa pierścieniowa 60 LED, otwór 60 mm, średnica 95 mm, wysokość 30 mm | 80 zł | [Allegro, katemedia_pl](https://allegro.pl/oferta/oswietlacz-lampa-led-do-mikroskopu-pierscieniowa-ring-do-mikroskopu-60-18087362075). Ma ściemniacz i własny zasilacz do gniazdka (13 V), nie USB |
| Profil aluminiowy 2020, 400–500 mm | ok. 17 zł | [Botland, 500 mm](https://botland.store/profiles/17318-profile-v-slot-2020-anodized-silver-500mm-5904422378516.html) |
| Karta microSD 16 GB lub większa | ok. 25 zł | |
| Zasilacz 5 V / 2,5 A micro USB | ok. 25 zł | Tylko do Pi. **Nie pomyl go z zasilaczem lampy, który daje 13 V** |
| Przejściówka mini HDMI na HDMI | ok. 10 zł | |
| Śruby i nakrętki (niżej) | ok. 20 zł | |
| Filament PETG, ok. 200 g | ok. 15 zł | Tubus i głowica z czarnego |
| **Razem** | **ok. 365 zł** | |

**Śruby:**

- 8 × śruba M4×10 i nakrętka młoteczkowa M4 do rowka 6 mm
- 1 × śruba M5×60 z łbem sześciokątnym i pełnym gwintem, nakrętka M5, nakrętka samohamowna M5, 2 podkładki
- 2 × M3×20 z nakrętkami oraz 1 × M3×12
- 4 × wkręt M2×6 (kamera) i 4 × wkręt M2,5×8 (Raspberry Pi)
- 4 × wkręt do drewna 4×20 i deska lub płyta ok. 30 × 25 cm, grubość 18 mm

## Co zobaczysz na monitorze

Wartości są obliczone dla obiektywu 16 mm, jasności F2,0 i monitora 24".

| Odległość obiektyw–płytka | Cały kadr | Powiększenie | Po pierwszym zoomie | Powiększenie | Głębia ostrości |
| --- | --- | --- | --- | --- | --- |
| 15 cm | 30 × 17 mm | 17× | 23 × 13 mm | 24× | ok. 1 mm |
| 18 cm | 37 × 21 mm | 14× | 28 × 16 mm | 19× | ok. 1,3 mm |
| 20 cm | 42 × 23 mm | 13× | 31 × 17 mm | 17× | ok. 1,6 mm |

Lampa sięga ok. 13 mm niżej niż obiektyw, więc tyle miejsca odejmij od odległości roboczej.

## Druk

Pliki są ułożone do druku i nie wymagają podpór. Ustawienia: PETG, warstwa 0,2 mm, 4 obrysy, wypełnienie 30%. Wystarczy stół 180 × 180 mm.

| Plik STL | Wymiary (mm) | Uwagi |
| --- | --- | --- |
| [1_stopa](stl/1_stopa.stl) | 90 × 90 × 55 | |
| [2_kolnierz_regulacji](stl/2_kolnierz_regulacji.stl) | 58 × 32 × 20 | |
| [3_wozek_z_ramieniem](stl/3_wozek_z_ramieniem.stl) | 136 × 64 × 32 | Leży na boku, mostek 21 mm |
| [4_glowica_OV5647_M12](stl/4_glowica_OV5647_M12.stl) | 89 × 62 × 26 | Czarny filament. Drukuj po zmierzeniu lampy |
| [5_tubus_M12_otwor_11_7](stl/5_tubus_M12_otwor_11_7.stl) | Ø 27 × 25 | Czarny, warstwa 0,12 mm |
| [5b_tubus_M12_otwor_11_85](stl/5b_tubus_M12_otwor_11_85.stl) | Ø 27 × 25 | Tylko gdy obiektyw nie wchodzi w 5 |
| [6_pokretlo](stl/6_pokretlo.stl) | Ø 26 × 12 | |
| [7_dyfuzor_lampy_95mm](stl/7_dyfuzor_lampy_95mm.stl) | Ø 100 × 10 | Biały lub bezbarwny filament, na wcisk na spód lampy |
| [wariant_glowica_CameraModule3](stl/wariant_glowica_CameraModule3.stl) | 89 × 62 × 26 | Opcjonalnie zamiast 4 i 5, dla Camera Module 3 bez przeróbek |

Śruby lampy muszą być od 2 do 10 mm od jej górnej krawędzi. Rozstaw otworów płytki kamery to 21 × 12,5 mm. Sprawdź oba wymiary suwmiarką.

Wymiary zmienisz na początku pliku `modele/generuj.py`. Nowe STL-e (wymagane numpy i scipy):

```bash
cd modele && python3 generuj.py ../stl
```

## Montaż

### Kamera i obiektyw

Matryca jest wrażliwa na kurz i ładunki, więc pracuj w czystym miejscu i dotknij wcześniej uziemionego metalu.

![Przekrój głowicy z kamerą, tubusem, lampą i dyfuzorem](obrazy/przekroj.jpg)

1. Najpierw sprawdź kamerę z oryginalną soczewką (`rpicam-hello -t 0`). Po przeróbce jej nie zwrócisz.
2. Wykręć małą soczewkę przeciwnie do ruchu wskazówek zegara. Trzyma ją kropla kleju, więc natnij klej ostrzem i kręć powoli. Zostaw czarną obudowę z szybką filtra podczerwieni.
3. Od razu połóż płytkę na głowicy, obudową czujnika w dół, w kwadratowy otwór. Złącze taśmy ma być od strony ramienia. Przykręć ją czterema wkrętami M2×6, bez dociągania na siłę.
4. Wkręć obiektyw M12 w tubus od strony szerokiego kołnierza. Obiektyw siedzi głęboko, więc obracaj go gumką ołówka dociśniętą do oprawki, nie do szkła. Pierwsze wkręcenie samo nacina gwint w plastiku.
5. Wsuń tubus w głowicę od dołu. Śruba M3×12 z boku go blokuje, na razie zostaw ją luźną.

### Statyw

1. Przykręć stopę do deski tak, żeby oś profilu wypadła 5–6 cm od tylnej krawędzi. Obiektyw znajdzie się 12 cm przed profilem.
2. Włóż profil w stopę i zablokuj czterema śrubami M4×10 z nakrętkami młoteczkowymi.
3. Wciśnij nakrętkę M5 w sześciokątne gniazdo kołnierza.
4. Wciśnij łeb śruby M5×60 w pokrętło, najlepiej na kroplę kleju. Przełóż śrubę przez podkładkę i tylną półkę wózka. Od spodu nałóż drugą podkładkę i nakrętkę samohamowną tak, żeby śruba obracała się lekko, ale bez luzu.
5. Wkręć śrubę w nakrętkę kołnierza i wsuń oba elementy razem na profil.
6. Dwie śruby M4 w kołnierzu dokręć mocno. W wózku użyj dwóch z jednej strony i dokręć je tylko tyle, żeby zniknął luz, a wózek dalej się przesuwał.
7. Przykręć głowicę pod ramieniem dwiema śrubami M3×20.
8. Przykręć Raspberry Pi na listwach ramienia, złączem kamery do przodu. Podłącz taśmę stykami do płytki po obu stronach.
9. Lampy jeszcze nie zakładaj, bo zasłoni śrubę M3 blokującą tubus.
10. Przypnij kabel HDMI i zasilający opaską do profilu, żeby nie szarpały ramienia.

### Pierwsze ustawienie ostrości

1. Połóż płytkę i ustaw obiektyw 15–18 cm nad nią, przy zwykłej lampce biurkowej.
2. Wysuwaj tubus po ułamku milimetra, aż obraz będzie ostry, i dokręć śrubę M3. Wystarczy to zrobić raz.
3. Załóż lampę pierścieniową, dokręć jej śruby w rowku głowicy, omijając otwór śruby M3, i wciśnij dyfuzor od spodu.
4. Na co dzień ostrość ustawiasz pokrętłem: jeden obrót to 0,8 mm, a zakres ok. 35 mm. Do większych zmian poluzuj kołnierz i przesuń całość.

## Program

Po instalacji obraz pojawia się sam po włączeniu zasilania, bez pulpitu i logowania.

1. W Raspberry Pi Imager nagraj **Raspberry Pi OS Lite (32-bit)**. W ustawieniach podaj użytkownika, Wi-Fi i włącz SSH.
2. Skopiuj folder `program` na Pi: `scp -r program uzytkownik@raspberrypi.local:`
3. Zaloguj się przez SSH i sprawdź kamerę: `rpicam-hello --list-cameras`. Powinna pojawić się nazwa `ov5647`.
4. Uruchom `bash program/instaluj.sh`, a potem `sudo reboot`.

| Działanie | Klawiatura USB | Przycisk między pinem a masą (pin 39) |
| --- | --- | --- |
| Zoom, kolejny krok | Z | pin 29 (GPIO5) |
| Zatrzymanie obrazu (żółta ramka) | spacja | pin 31 (GPIO6) |
| Zdjęcie do folderu `mikroskop_zdjecia` | S | pin 33 (GPIO13) |
| Wyłączenie Pi | brak | pin 33, przytrzymaj 3 s |
| Krzyż celowniczy | K | pin 35 (GPIO19) |
| Autofokus (tylko Camera Module 3) | F | pin 37 (GPIO26) |
| Obrót obrazu o 180° | O | brak |
| Koniec programu | Q | brak |

Klawiaturę podłączysz przez adapter micro USB OTG do portu oznaczonego USB. Przyciski są opcjonalne i nie wymagają rezystorów.

## Gdy coś nie działa

| Objaw | Co zrobić |
| --- | --- |
| `No cameras available` | Wyłącz Pi i włóż taśmę ponownie, stykami do płytki. Jeśli nie pomoże, dopisz `dtoverlay=ov5647` w `/boot/firmware/config.txt` |
| Czarny ekran mimo wykrytej kamery | Zatrzymaj program (`sudo systemctl stop mikroskop`) i uruchom `rpicam-hello -t 0`. Błędy programu pokaże `journalctl -u mikroskop` |
| Ostrość wypada za blisko | Wsuń tubus głębiej |
| Ostrość wypada za daleko | Wysuń tubus |
| Różowy lub wyprany obraz | Filtr podczerwieni wypadł razem z soczewką. Używaj tylko światła LED |
| Odblaski na cynie | Załóż dyfuzor (część 7) i przyciemnij lampę |
| Obraz drży | Dokręć śruby M4 wózka, odciąż kabel HDMI |
| Obraz mętnieje z czasem | Topnik osiada na obiektywie. Ustaw wyciąg z boku i czyść szkło alkoholem izopropylowym |

## Źródła

- [Przeróbka kamery Pi na gwint M12 z drukowanym uchwytem (StereoNinja)](https://github.com/StereoNinja/StereoNinja/wiki/Converting-a-Raspberry-Pi-camera-to-M12-thread)
- [Rapiscope, mikroskop do lutowania na Raspberry Pi](https://github.com/mmalecki/rapiscope)
- [Dokumentacja Picamera2](https://pip-assets.raspberrypi.com/categories/1044-raspberry-pi-ai-camera/documents/RP-008156-DS-3-picamera2-manual.pdf)
- [Parametry kamer Raspberry Pi](https://www.raspberrypi.com/documentation/accessories/camera.html)
