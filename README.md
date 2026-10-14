# Telegraphen-Gegenstelle

**Ein Kasten, sieben Epochen.** Eine authentische Gegenstelle für echte Exponate: Zeigertelegraph (Hipp, 1847), Hughes-Typendrucker (1855), Ferndrucker Patent Hoffmann (1895), Lorenz-Fernschreiber (ITA2, 50 Bd), DEC VT52 (1975), DEC LA100 (1982) und Bildschirmtext mit dem MUPID (1984). Gebaut vom RCCW (OE6ZNG) für den 40C3 und das Museum Echophysics in Pöllau.

> Was im Original in Stückzahl gefertigt wurde – Tasten, Hebel, Typen, Papier – bildet die Software nach.
> Was über die Leitung geht, ist echt: Strom, Spannung, Polarität, Zeitverhalten und Synchronismus, ohne Kompromiss.

**→ [Einstiegsseite mit Zeitleiste](https://rccw.codeberg.page/telegraph/)** (Codeberg Pages)

## Inhalt

| Verzeichnis | Inhalt |
| --- | --- |
| `index.html` | Einstiegsseite: Zeitleiste, Codierung im Vergleich, Aufbau |
| `emulation/` | sieben Touch-Emulationen, je eine HTML-Datei ohne Abhängigkeiten (WebSerial / WLAN zum Kasten) |
| `kiosk/` | `telegraph-kiosk.sh`: Ubuntu-24.04-Notebook (Medion Akoya E3216) als Kiosk-Terminal, eine Rolle je Gerät |
| `btx-zentrale/` | Btx-Zentrale in Python: CEPT-Seiten an den MUPID über V.24 1200 8N1, dynamische Seiten (`*ls#`) |
| `KONZEPT.md` | Konzept: Leitsatz, Leitungselektronik je Port, Messplan, Zeitplan |

## Paradedemo

Am Hipp-Zeigertelegraphen `ls` wählen → Kasten → `tty` an Unix V7 (SIMH, PDP-11) → Verzeichnis auf der DEC LA100. Am MUPID `*ls#` → dieselbe Liste als Btx-Seite.

## Stand

Emulationen, Kiosk und Btx-Zentrale: Rev A, im Browser getestet, noch nicht an den Originalen. Offen: Messtermin im Museum, Pico-Firmware des Leitungsprozessors, Leitungselektronik, Konformitätsprüfung Original gegen Kasten.

## Mitmachen

Gesucht: Messwerte von Originalen (Ankerzeiten, Stromstöße, Spulendaten), Zugang zu Hughes, Baudot oder DBT-03, Unterlagen zur V.24-Schnittstelle des MUPID. Verwandt: [realraum/mupid](https://github.com/realraum/mupid).

## Lizenz

Code [GPL-3.0](LICENSE), Texte und Zeichnungen [CC BY-SA 4.0](LICENSE-CC-BY-SA-4.0.md). Hinweise auf Quellen: Stiller, *Elektroinstallateur II* (Siemens-Ferndrucker); *Das Neue Universum* 1898 (Hoffmann); CEPT T/CD 06-01.
