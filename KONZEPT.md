# Telegraphen-Gegenstelle — Konzept 40C3

Stand 14. Oktober 2026 · RCCW OE6ZNG · Rev A

> Arbeitsfassung des Konzepts. Emulationen, Kiosk und Btx-Zentrale: siehe [Einstiegsseite](index.html) und [README](README.md).

## Leitsatz

**Was im Original in Stückzahl gefertigt wurde – Tasten, Hebel, Typen, Papier – bildet die Software nach. Was über die Leitung geht, ist echt: Strom, Spannung, Polarität, Zeitverhalten und Synchronismus ohne jeden Kompromiss.**

Die Grenze liegt an der Anschlussklemme. Links davon darf alles Bildschirm sein, rechts davon muss sich der Kasten so verhalten, dass ein Originalgerät den Unterschied nicht bemerkt – weder am Timing noch an der Last.

Daraus folgen drei Regeln:

1. **Der Kasten ist das Gerät, nicht der Browser.** Laufwerk, Synchronisation, Ankerzeiten und Impulsbildung sitzen im Kasten. Die Verbindung Notebook–Kasten ist das Gestänge zwischen Tastatur und Werk und gehört zur nachgebildeten Mechanik.
2. **Elektrisch gleichwertig.** Jeder Leitungsport bildet die Last der Originalspule nach (Widerstand, möglichst auch Induktivität), damit Ankerzeiten, Stromstöße und Schleifenregelung der Originale unverändert bleiben.
3. **Nachweisbar.** Jede Betriebsart wird mit Oszilloskop oder Logikanalysator gegen das Original geprüft. Was nicht deckungsgleich ist, gilt als Fehler, nicht als Vereinfachung.

Nicht-historische Konventionen (etwa das Zeilenende für die Linux-Kette) verwenden auf der Leitung nur Signale, die das Original selbst erzeugen kann, und sind als „nicht historisch“ gekennzeichnet.

## Ziel und Paradedemo

Gebaut wird eine **universelle Telegraphen-Gegenstelle**: ein handlicher Kasten, der mit echten Exponaten aus 170 Jahren Nachrichtentechnik spricht und zwischen ihnen vermittelt. Die Paradedemo: **am Hipp-Zeigertelegraphen `ls` eingeben, auf der DEC LA100 das Verzeichnis einer Unix-Maschine ausgeben.**

| Einsatz | Gegenstellen | Leitung |
| --- | --- | --- |
| 40C3 (Ende Dezember 2026) | vier Touch-Notebooks mit Emulationen (Hipp, Hughes, Ferndrucker, LA100, VT52, Lorenz, Btx – je nach Aufbau) | echte Leitungen zwischen Kasten und Notebooks, Stromschleife mit niedriger Spannung |
| Museum Echophysics | Lorenz-Fernschreiber, DEC VT52, Hipp-Zeigertelegraph (Neuchâtel), DEC LA100, Hughes, Fernschreibmaschine Patent Hoffmann (1895), MUPID C2A2 | dieselben Klemmen, volle Linienspannung |

Im Museum wird das Notebook abgezogen und das Original an dieselbe Klemme gesteckt – sonst ändert sich nichts. Unix V7 auf einer emulierten PDP-11 (SIMH) liefert dabei das System, für das Fernschreiber und DEC-Terminals gebaut wurden.

## Software und Leitung je Gerät

Für jedes Gerät ist festgelegt, was nachgebildet wird und was auf der Leitung original bleiben muss.

| Gerät | Software bildet nach | Leitung, ohne Kompromiss | Spürbare Mechanik im Kasten |
| --- | --- | --- | --- |
| Hipp-Zeigertelegraph (Siemens-Prinzip, Selbstunterbrechung) | Zeigerscheibe, Tastenkranz | Reihenschleife mit Batterie, eigener Unterbrecherkontakt, Ankerzeiten, Schrittzählung; das Tempo gibt das Original vor | Kleinrelais als Anker, klappert im Gleichtakt mit dem Hipp |
| Hughes-Typendrucker (1855) | Klaviatur (28 Tasten nach Museumsfoto), Typenrad, Papierstreifen | ein Stromstoß pro Zeichen im richtigen Sektor, synchrones Laufwerk mit Phasenkorrektur, Sperrzeit nach dem Druck | Linienstrommesser |
| Fernschreibmaschine Patent Hoffmann (1895) und Siemens-Ferndrucker | Tastatur 4 × 7 mit Lett./Chif., zweiteiliges Typenrad, Papierstreifen | Wechselstrom-Schrittschaltung: abwechselnd ±12 V über 50 Ω, ein Schritt je Polwechsel, 28 Schritte je Umlauf; Dauerstrom für den Druck; Start aus Buchstabenweiß, Auslaufen in die Ruhelage; Einfachleitung mit Erde | gepoltes Linienrelais, Linienstrommesser |
| Lorenz-Fernschreiber | Tastatur, Blatt- oder Streifenausgabe, Bu/Zi-Umschaltung | Start-Stopp, 50 Bd, ITA2, Stromschleife 40 mA (Einfach- oder Doppelstrom laut Messung) | gepoltes Telegraphenrelais, Linienstrommesser |
| DEC VT52 | Bildschirm in Phosphoroptik | RS-232 (oder Stromschleife laut Ausstattung), ASCII, Escape-Sequenzen | – |
| DEC LA100 | Tastatur, Endlospapier, Druckkopf | RS-232, echte Baudrate und Format, XON/XOFF | – |
| MUPID C2A2 (Bildschirmtext) | Bildschirm 40 × 24 in CEPT-Darstellung, Tastatur mit `*` und `#` | V.24, 1200/1200 Bd, 8N1, direkt an die Btx-Zentrale; CEPT-Profil 1 unverändert; V.23-Modem/DBT-03 später | – |

Die Notebook-Hilfen – Tastenpuffer beim Hughes, automatische Weiß-Tasten, Zeilenende-Konvention – ersetzen nur das Geschick des Bedieners. Auf der Leitung erscheinen weiterhin ausschließlich Signale, die das Original selbst erzeugen würde.

### Hoffmann und Siemens-Ferndrucker: Wechselstrom-Schrittschaltung

Die Fernschreibmaschine Patent Hoffmann (Nr. 54082, Inv.-Nr. 54.851, 1895) und der Siemens-&-Halske-Ferndrucker sind dieselbe Bauart: ein Schrittschaltwerk, also ein druckender Zeigertelegraph. Hoffmann zieht die Triebfeder von Hand auf (T-Griff), Siemens lässt einen Motor eine Spiralfeder im Federhaus nachspannen. Gemeinsam sind 28 Tasten mit Buchstaben- und Ziffernweiß, zweiteiliges Typenrad und etwa 120 Zeichen pro Minute (\[Stiller, Elektroinstallateur II, S. 288–292\]; [Das Neue Universum 1898](https://epilog.de/der-hoffmannsche-fernschreiber.das-neue-universum.1898)).

Leitung nach Stiller:

- **Speisung:** Batterie 24 V, Mitte geerdet (±12 V), 50-Ω-Widerstände vor dem Stromwender, Einfachleitung mit Erdrückleitung.
- **Schritt:** Eine motorgetriebene Bürste läuft über 28 Segmente, abwechselnd an Plus und Minus. Gepolte Linienrelais an beiden Enden steuern den Fortschaltemagneten; seine Palette gibt das Steigrad (2 × 14 Zähne) je Polwechsel um einen Schritt frei.
- **Druck:** Ein gedrückter Stift hält den Senderarm an; der Stromwender bleibt auf einem Segment stehen und liefert Dauerstrom für die Tastendauer. Nur darauf spricht der träge Druckmagnet an.
- **Gleichlauf:** Jede Übermittlung beginnt mit Buchstabenweiß aus der Ruhelage; ohne Tastendruck laufen beide Apparate aus und bleiben auf Buchstabenweiß stehen.
- **Bedienregel:** Die nächste Taste drücken, bevor die vorige losgelassen wird.
- **Unterbrechungstaste:** Der Empfänger legt positiven Dauerstrom auf die Leitung; beide Apparate bleiben stehen.
- **Prüfwert:** Auch bei angezogenem Druckhebel mindestens 12 V zwischen Mittel- und Endpolklemme.

Im Kasten läuft beides über denselben Port: eine H-Brücke mit ±12 V und 50 Ω gegen Erde erzeugt die Polwechsel im Sendertakt und hält beim Zeichen die Polarität; die Empfangsseite zählt Umkehrungen, erkennt den langen Stoß als Druck und das Auslaufen als Rückkehr in die Ruhelage. Stiller erwähnt zugleich die Erprobung des Start-Stopp-Apparats von Morkrum-Kleinschmidt – der Übergang zum Lorenz-Fernschreiber.

## Systemarchitektur

Der Kasten teilt die Arbeit: Der Pico 2 W erledigt alles Zeitkritische an der Leitung, der Raspberry Pi 5 liefert das Betriebssystem. Linux auf dem Pi allein schafft die Ankerzeiten des Hipp und das Bit-Timing des Lorenz nicht garantiert; die PIO des RP2350 schon.

*(Blockschaltbild: Gegenstellen → Kasten mit Pico 2 W und Raspberry Pi 5 → Unix V7 / Debian / Btx-Zentrale; als Zeichnung auf der Einstiegsseite im Abschnitt „Aufbau“.)*

Der Pico meldet sich am Pi als vier serielle Ports an. Für Unix ist jede antike Maschine damit ein gewöhnliches `tty`; der Stöpselumschalter wählt, ob es an Unix V7 unter SIMH oder an Debian hängt.

## Leitungselektronik je Port

Jeder Port ist galvanisch vom Pico getrennt, strombegrenzt und beginnt mit einem Messmodus, bevor er Leistung auf ein Exponat gibt.

| Port | Senden | Empfangen | Speisung und Schutz |
| --- | --- | --- | --- |
| Stromschleife (Lorenz) | gepoltes Telegraphenrelais; OptoMOS umschaltbar parallel als leiser Betrieb und Rückfallebene | Optokoppler in der Schleife mit Verpolschutzdiode | Konstantstromquelle 20/40/60 mA (LM317 als Stromregler) an isoliertem DC-DC-Wandler, 60–120 V; Congress mit niedriger Spannung |
| Selbstunterbrecher (Hipp) | Kleinrelais als Anker, öffnet nach simulierter Ankerzeit | Strommessung per Optokoppler oder Shunt mit Isolationsverstärker | TVS-Diode gegen die Induktionsspitze der Hipp-Spule; Funkenlöschung so bemessen, dass der Originalanker nicht langsamer abfällt |
| Synchron-Impuls (Hughes) | sektorgenauer Stromstoß über OptoMOS oder Relais | Impulserkennung mit Zeitstempel für die Phasenkorrektur | Stoßstrom und Polarität laut Messung am Original |
| Wechselstrom-Schritt (Hoffmann, Siemens-Ferndrucker) | H-Brücke ±12 V über 50 Ω gegen Erde: Polwechsel im Sendertakt, Polarität halten für den Druck | gepoltes Relais oder Komparator mit Polaritätserkennung; Umkehrungen zählen, langen Stoß als Druck werten | in der Mitte geerdete 24-V-Speisung wie im Original; Strombegrenzung, Unterbrechung (positiver Dauerstrom) erkennen |
| RS-232 (VT52, LA100, MUPID) | MAX3232 hinter digitalem Isolator | dito | optional 20-mA-Stromschleifenport; MUPID-Port fest 1200 Bd 8N1 |

**Spulennachbildung:** Jeder Port bekommt eine umschaltbare Ersatzlast mit Widerstand und Induktivität der jeweiligen Originalspule. Ist kein Original angeschlossen, sieht die Gegenseite trotzdem die richtige Last.

**Anzeige:** Drehspul-Linienstrommesser an Hipp, Hughes und Lorenz, dazu ein Stöpselumschalter wie im Telegraphenamt zur Wahl von Leitung, Betriebsart und Zielsystem (Unix V7 oder Debian).

## Software-Stand

Sieben Emulationen, das Kiosk-Paket und eine Btx-Zentrale sind fertig (Rev A, je eine HTML-Datei ohne externe Ressourcen). Getestet ist bisher die Bedienung im Browser, nicht die Leitung.

| Teil | Datei | Stand |
| --- | --- | --- |
| Zeigertelegraph | zeigertelegraph.html | Rev A: Messingscheibe mit Tastenkranz, Selbstunterbrecher-Simulation, Zeilenende durch Halten auf dem Kreuz |
| Blattschreiber LA100 | la100.html | Rev A: DEC-artige Touch-Tastatur, Endlospapier, Druckgeschwindigkeit, Überdruck mit BS, XON/XOFF, WebSerial direkt an ein getty |
| Hughes-Typendrucker | hughes.html | Rev A: Klaviatur nach Museumsfoto, Typenrad mit 56 Typen, Stiftkreis, Linienstrom-Oszilloskop |
| Ferndrucker Hoffmann/Siemens | ferndrucker.html | Rev A: Hoffmann-Tastatur 4 × 7 mit Lett./Chif. und Synchronisme, zweiteiliges Typenrad, Stromwender mit Stiftbüchse, ±12-V-Oszilloskop, Halten bis zur nächsten Taste, Auslaufen auf Buchstabenweiß |
| Kiosk | telegraph-kiosk.sh | Rev A: Ubuntu 24.04 auf Medion Akoya E3216, cage + Chrome, Autologin, Rolle je Gerät |
| Lorenz-Fernschreiber | lorenz.html | Rev A: ITA2 mit Bu/Zi, 50 Bd Start-Stopp, Wer-da/Kennung, Klingel, Blattschreiber, Start-Stopp-Oszilloskop |
| DEC VT52 | vt52.html | Rev A: 80 × 24, voller VT52-Escape-Satz, Tastenblock PF1–PF4, grüner Phosphor |
| Bildschirmtext-Terminal | btx.html | Rev A: CEPT-Decoder (Profil 1, serielle/parallele Attribute, Mosaik, G2-Umlaute, Dienstzeile), 1200 Bd, eingebaute Demoseiten |
| Btx-Zentrale | btx-zentrale/zentrale.py | Rev A: Seitenserver über V.24/TCP/stdio, Seiten als Textdateien mit Farb-/Mosaik-Tokens, dynamische Seiten (ls, Uhr, Shell) |
| Pico-Firmware Leitungsprozessor | – | offen |
| SIMH Unix V7 mit vier Leitungen | – | offen |

**Protokoll Browser–Kasten** (Textzeilen über WebSocket oder WebSerial, ein Pfad je Rolle unter `ws://perflex-telegraph.local:81/`):

- Zeigertelegraph: `TASTE n` → Kasten; `SCHRITT n`, `HALT n`, `ZEICHEN hh`, `STROM mA` → Browser
- Hughes: `TASTE n` → Kasten; `SYNC U/min`, `IMPULS n`, `STROM mA` → Browser
- Ferndrucker: `TASTE n`, `UNTERBRECHUNG` → Kasten; `SCHRITT n`, `DRUCK n`, `RUHE`, `LINIE +|-|0` → Browser
- LA100, VT52, Btx: roher Bytestrom in beide Richtungen (Btx: CEPT, 1200 Bd 8N1)
- Lorenz: ITA2-Codes 0..31 je Byte, `0x80+n` = n Sekunden Dauerzeichen (Klingel/Unterbrechung)

Zeilenende für die Linux-Kette (nicht historisch): Hipp = Zeiger ruht länger auf dem Kreuz; Hughes = Zeichen-Weiß unmittelbar gefolgt von Buchstaben-Weiß. Großbuchstaben-Geräte bekommen auf Unix-Seite `stty iuclc`, wie 1975 an der Teletype.

## Messplan Museum und Konformitätsprüfung

Der erste Museumstermin ist ein reiner Messtermin: Er liefert die Parameter für Leitungselektronik und Firmware und die Referenzaufzeichnungen für den Nachweis. Werkzeug: Oszilloskop mit Stromzange, Logikanalysator, LCR-Messgerät, Fotos von Innenleben, Klemmen und Typenschild.

**Zu messen je Gerät**

- [ ] Hipp: Positionen auf der Zeigerscheibe, Lage des Kreuzes, Zeichen außer Buchstaben, Batteriespannung im Original, Spulenwiderstand und -induktivität, Anzugs- und Abfallstrom, freie Schrittfrequenz, Stromverlauf mit Ankerlaufzeit und Kontaktprellen
- [ ] Hughes: tatsächliche Drehzahl, Stoßstrom, Polarität und Impulsdauer, Spulendaten, Sperrzeit nach dem Druck, welche Weiß-Taste Buchstaben- bzw. Zeichen-Weiß ist, Zeichen über den unteren Tasten (über Q eventuell É)
- [ ] Hoffmann: Standort und Zustand klären (funktionsfähig, darf geöffnet werden?); läuft das Typenrad im Leerlauf oder steht es; Polwechsel-Schritte wie beim Siemens-Ferndrucker?; Schrittfrequenz und Dauer des Druckstroms; Leitungspegel und Polarität; Funktion von „Synchronisme“ und der beiden Hebel „Transmission“; Zeichenbelegung der 28 Tasten
- [ ] Lorenz: Einfach- oder Doppelstrom, Sollstrom, Linienspannung, Spulenwiderstand, Schrittlänge (50 Bd = 20 ms), Stoppschrittlänge
- [ ] VT52: Schnittstellenausstattung (RS-232 oder Stromschleife), Baudraten, Datenformat
- [ ] LA100: Baudraten, Datenformat, Flusssteuerung, Stromschleifen-Option, Sixel-Fähigkeit; Farbband und Endlospapier besorgen

**Konformitätsprüfung**

1. Leitung **Original gegen Original** aufzeichnen (wo zwei Geräte oder eine bekannte Gegenstelle vorhanden sind).
2. Dieselbe Leitung **Original gegen Kasten** aufzeichnen.
3. Beide Aufzeichnungen übereinanderlegen: Strompegel, Flanken, Schrittlängen, Ankerzeiten, Impulslage im Sektor.
4. Abweichungen außerhalb der Streuung des Originals gelten als Fehler und werden in Firmware oder Ersatzlast korrigiert.

Die übereinandergelegten Oszillogramme kommen als Tafel neben das Objekt auf dem Congress.

## Zeitplan bis 40C3

Der Messtermin im Museum steht am Anfang, weil Leitungselektronik und Firmware von seinen Werten abhängen. Die letzte Woche vor dem Congress bleibt frei.

| Arbeitspaket | Zeitraum 2026 |
| --- | --- |
| Messtermin Museum | 19.–25. Oktober |
| Leitungselektronik | 26. Oktober – 15. November |
| Pico-Firmware Leitungsprozessor | 26. Oktober – 22. November |
| SIMH Unix V7, Kiosk-Feinschliff | 9.–29. November |
| Gehäuse, Relais, Instrumente, Tafel | 23. November – 13. Dezember |
| Konformitätsprüfung (2. Museumstermin) | 30. November – 6. Dezember |
| Generalprobe, Puffer | 14.–20. Dezember |
| 40C3 | 27.–30. Dezember (zu bestätigen) |

Elektronik, Firmware und Web-Emulationen laufen parallel; die Konformitätsprüfung braucht einen zweiten Museumstermin Anfang Dezember.

### Offene Punkte und Risiken

- **Kritischer Pfad:** Ohne Messwerte von Hipp und Hughes keine verlässliche Ankerzeit, Stoßstrom oder Ersatzlast. Der Messtermin darf nicht rutschen.
- **Exponate schonen:** Volle Linienspannung nur im Museum und erst nach dem Messmodus; auf dem Congress Stromschleife mit niedriger Spannung.
- **Beschaffung:** gepolte Telegraphenrelais, Drehspulinstrumente, Stöpselumschalter, Farbband und Endlospapier für die LA100.
- **Hughes-Belegung:** Weiß-Tasten und untere Zeichen sind nur vom Foto abgeleitet und am Original zu prüfen.
- **Unix-Seite:** SIMH-Terminalleitungen auf die USB-Ports des Pico legen ist noch nicht erprobt; Gast-Login in einem Container, damit ein `rm` nichts Echtes trifft.
- **Bedienung:** WebSerial verlangt pro Sitzung einmal Antippen von „Verbinden“; WLAN-Betrieb über den Kasten umgeht das.
- **Congress-Termin:** üblicherweise 27.–30. Dezember, für 2026 noch zu bestätigen.

---

Text und Zeichnungen: CC BY-SA 4.0 · Code: GPL-3.0 · RCCW OE6ZNG
