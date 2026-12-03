# Adventures of the Dino Girl – C64

Natives C64-Jump'n'Run nach dem Browserspiel [dino-girl](https://github.com/kolkrabeofdoom/dino-girl).
> **Alpha.** Stand: Vertical Slice – Kapitel 1 „Nachtpark“ ist von vorne bis zum Nest spielbar.
> Grafik, Steuerungsgefühl und Tempo sind noch nicht fertig, getestet wurde bisher nur in VICE.

## Was drin ist

- Weiches Horizontal-Scrolling (50 Bilder/s, Feinscroll plus Neuaufbau im unteren Rand)
- Dino Girl mit Doppelsprung, Stampf-Attacke, Coyote-Zeit und Sprungpuffer wie im Original
- Stofftier-Eisbär werfen
- Fuchs (hüpft), Giraffe (bemerkt dich und sprintet), Nilpferd (rollt sich ein), Bär (hält zwei Würfe aus).
  Gegner werden befreundet, nicht besiegt: Herzchen, „SORRY!“
- Münzen (drehen sich), Stacheln, Abgründe, Checkpoints pro Zone
- Der Kolkrabe fliegt an jedem Zonenschild ein und kommentiert die letzte Zone
- Nachtstadt mit Häuserzeile, Laternen, Bänken, Sternenhimmel und Mond
- Musik: die Stücke `park`, `daecher` und `altstadt` aus `js/music.js`, direkt übernommen
  (Arpeggio, Melodie, Bass und Schlagzeug auf drei SID-Stimmen)

## Steuerung

Joystick in Port 2 oder Port 1, oder die Tastatur:

| Aktion | Joystick | Tastatur |
|---|---|---|
| Laufen | links / rechts | `A` `D` oder Cursor links/rechts |
| Springen, in der Luft nochmal: Double Jump | hoch | `W`, Leertaste, Cursor hoch |
| Stampf-Attacke (in der Luft) | runter | `S`, Cursor runter |
| Stofftier-Eisbär werfen | Feuer | `F`, `X` |
| Starten | Feuer | Leertaste, `RETURN` |
| Pause | | `RUN/STOP` |
| Musik an/aus | | `M` |

## Bauen

Braucht [oscar64](https://github.com/drmortalwombat/oscar64), Python 3 mit Pillow und Node.js.
Die Level- und Musikdaten kommen aus dem Browserspiel, das daneben liegen sollte:

```
make DINO=../dino-girl          # build/dinogirl.prg und build/dinogirl.d64
make run                        # in VICE starten
```

`tools/gen_data.py` erzeugt `src/data.h` (Zeichensätze, Sprites, Karte, Gegner, Texte, Musik).
Die Pixelkunst steht als Text in `tools/art.py`.

Testen ohne Joystick: `oscar64 -n -O2 -dAUTOPLAY …` baut eine Fassung, die von selbst durchläuft;
mit `-dPROFILE` zeigt sie die Rechenzeit pro Bild in Rasterzeilen an.

## Releases

Ein Tag `v…` (z. B. `v0.3.0-alpha`) baut über GitHub Actions PRG und D64 und legt ein Release an;
die Notizen kommen aus `docs/releases/<tag>.md`, erste Zeile ist der Titel. Tags mit Bindestrich werden
als Vorabversion markiert. Alternativ von Hand unter „Actions → Release“ mit Versionsnummer.

## Technik

| Bereich | Lösung |
|---|---|
| Maßstab | Spielwelt 1280×720 → geteilt durch 4. Boden (y 610) liegt genau auf Zeile 22 |
| Bildschirm | Zeile 0 HUD, Zeilen 1–5 fester Sternenhimmel, ab Zeile 6 scrollende Karte (Multicolor) |
| Speicher | Bank 3: Sprites $C000 und $D000 (unter I/O), Bildschirm $C800, Zeichensätze $E000/$E800; Grafikdaten unter dem BASIC-ROM |
| Kachelfarben | Blau (Himmel), Schwarz (Silhouetten), Braun (Ziegel), Gelb (Licht) |
| Sprites | Ein Multicolor-Sprite je Figur: schwarze Kontur, Weiß, eine Körperfarbe |
| Figuren | `tools/figures.py`, als Text (ein Zeichen je Doppelpixel). Laufbilder und Sitzen werden abgeleitet |
| Musik | eigener Sequencer im Raster-Interrupt, Effekte leihen sich Stimme 1 oder 3 |

## Offen

- Probespiel auf echter Hardware (bisher nur VICE)
- Figuren: schlichter Spielstil, noch nicht final
- Kapitel 2–6, Bosse, Baby-Dino, Laden, Sticker, Geheimlevel „Rauschen“

## Lizenz

Code unter GPL, Grafik, Musik und Texte unter Creative Commons BY-NC-SA.
Der Textzeichensatz stammt aus den [MEGA65 Open ROMs](https://github.com/MEGA65/open-roms) (LGPL-3.0),
mit eigenen Zeichen für Umlaute, Herzen, Münze, Sterne und Mond.

Kontakt: Kolkrabe of Doom
