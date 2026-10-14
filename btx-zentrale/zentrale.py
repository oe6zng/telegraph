#!/usr/bin/env python3
"""
Btx-Zentrale für den MUPID (und andere CEPT-Terminals)
RCCW · OE6ZNG · Rev A

Liefert Bildschirmtext-Seiten (CEPT T/CD 06-01, Profil 1, 7-Bit-Steuerfolgen) an ein Terminal
über eine serielle Schnittstelle (Vorgabe 1200 Bd, 8N1) oder zum Testen über TCP/stdio.

Aufruf:
  ./zentrale.py --seriell /dev/ttyUSB0            MUPID an V.24, 1200 8N1
  ./zentrale.py --tcp 2323                        Test: nc localhost 2323  (Bytestrom wie am Terminal)
  ./zentrale.py --stdio                           Test im Terminalfenster
  ./zentrale.py --seiten ./seiten --ls-verzeichnis /home/hipp

Seitenwahl am Terminal:  *Seite#   (Seite = Nummer oder Name)   ·   *#  Startseite   ·   #  nächste Seite
                         Ziffer allein = Kurzwahl laut Seite    ·   *09# Seite neu laden

Seitenformat (seiten/<name>.txt): Kopfzeilen "schlüssel: wert", Leerzeile, dann bis zu 23 Zeilen à 40 Zeichen.
  titel: …          Titel (nur Protokoll)                naechste: …     Seite für #
  hintergrund: f    Bildschirmfarbe 0..7                 wahl: 1=seite 2=seite …   Kurzwahl-Ziffern
  dynamisch: name   Seite wird aus Funktion erzeugt      kosten: 0,00    Anzeige in Zeile 24
Inline-Token im Text: {schwarz}{rot}{gruen}{gelb}{blau}{magenta}{cyan}{weiss}  Vordergrund
                      {bg:rot} …  Hintergrund der Zeile  ·  {dh} Doppelhöhe  ·  {blink}  ·  {normal}
                      {mosaik}…{text}  Mosaikzeichen (Blockgrafik, Zeichen 0x20..0x3F/0x60..0x7F)
Farben: 0 schwarz 1 rot 2 grün 3 gelb 4 blau 5 magenta 6 cyan 7 weiß
"""
import argparse, os, pwd, grp, socket, subprocess, sys, threading, time, datetime, re

# ---------------------------------------------------------------- CEPT-Grundbausteine (7-Bit-Form)
ESC, SS2, SO, SI = b"\x1b", b"\x19", b"\x0e", b"\x0f"
CLS, HOME, APA = b"\x0c", b"\x1e", b"\x1f"
CURSOR_AN, CURSOR_AUS = b"\x11", b"\x14"
FARBEN = {"schwarz": 0, "rot": 1, "gruen": 2, "grün": 2, "gelb": 3, "blau": 4, "magenta": 5, "cyan": 6, "weiss": 7, "weiß": 7}

def fg(c):               return ESC + bytes([0x40 + (c & 7)])          # Vordergrund (serielles Attribut)
def bg(c):               return ESC + bytes([0x50 + (c & 7)])          # Hintergrund
def doppelhoehe():       return ESC + b"\x4d"
def normalgroesse():     return ESC + b"\x4c"
def blinken():           return ESC + b"\x48"
def stetig():            return ESC + b"\x49"
def bildschirmfarbe(c):  return ESC + b"\x23\x20" + bytes([0x50 + (c & 7)])
def zeilenfarbe(c):      return ESC + b"\x23\x21" + bytes([0x50 + (c & 7)])
def cursor(y, x):        return APA + bytes([0x40 + y, 0x40 + x])      # 1-basiert
def dienstbeginn(y=24):  return b"\x1f\x2f\x40" + bytes([0x40 + y])     # Dienstmeldung (Zeile 24)
def dienstende():        return b"\x1f\x2f\x4f"
def parallel_attribute():return ESC + b"\x22\x41"
def seriell_attribute(): return ESC + b"\x22\x40"

# Umlaute und Sonderzeichen über den G2-Zeichensatz (SS2 + diakritisches Zeichen + Grundbuchstabe)
G2 = {"ä": b"\x19\x48a", "ö": b"\x19\x48o", "ü": b"\x19\x48u", "Ä": b"\x19\x48A", "Ö": b"\x19\x48O", "Ü": b"\x19\x48U",
      "ß": b"\x19\x7b", "é": b"\x19\x42e", "è": b"\x19\x41e", "à": b"\x19\x41a", "§": b"\x19\x27", "°": b"\x19\x30",
      "€": b"EUR", "·": b"-", "–": b"-", "—": b"-", "„": b'"', "“": b'"', "”": b'"', "‚": b"'", "‘": b"'", "’": b"'", "…": b"..."}

def text_cept(s):
    out = bytearray()
    for ch in s:
        if ch in G2: out += G2[ch]
        elif 0x20 <= ord(ch) < 0x7f: out += ch.encode("ascii")
        else: out += b"?"
    return bytes(out)

TOKEN = re.compile(r"\{([a-zäöü:0-9]+)\}", re.I)

def zeile_cept(zeile, breite=40):
    """Eine Textzeile mit Inline-Token in CEPT umsetzen; Länge auf 40 sichtbare Zeichen begrenzen."""
    out, sichtbar, mosaik, pos = bytearray(), 0, False, 0
    for m in TOKEN.finditer(zeile):
        stueck = zeile[pos:m.start()]; pos = m.end()
        rest = max(0, breite - sichtbar); stueck = stueck[:rest]
        out += stueck.encode("ascii", "replace") if mosaik else text_cept(stueck); sichtbar += len(stueck)
        t = m.group(1).lower()
        if t in FARBEN: out += fg(FARBEN[t])
        elif t.startswith("bg:") and t[3:] in FARBEN: out += zeilenfarbe(FARBEN[t[3:]])
        elif t == "dh": out += doppelhoehe()
        elif t == "normal": out += normalgroesse() + stetig()
        elif t == "blink": out += blinken()
        elif t == "mosaik": out += SO; mosaik = True
        elif t == "text": out += SI; mosaik = False
    stueck = zeile[pos:][:max(0, breite - sichtbar)]
    out += stueck.encode("ascii", "replace") if mosaik else text_cept(stueck)
    if mosaik: out += SI
    return bytes(out)

# ---------------------------------------------------------------- Seiten
class Seite:
    def __init__(self, name, kopf, zeilen):
        self.name, self.kopf, self.zeilen = name, kopf, zeilen
        self.titel = kopf.get("titel", name)
        self.naechste = kopf.get("naechste")
        self.wahl = {}
        for teil in kopf.get("wahl", "").split():
            if "=" in teil:
                k, v = teil.split("=", 1); self.wahl[k.strip()] = v.strip()

    def cept(self, kosten=None):
        hg = FARBEN.get(self.kopf.get("hintergrund", "schwarz").lower(), 0)
        out = bytearray(CURSOR_AUS + CLS + parallel_attribute() + bildschirmfarbe(hg) + HOME)
        for i, z in enumerate(self.zeilen[:23]):
            out += cursor(i + 1, 1) + normalgroesse() + stetig() + fg(7) + zeile_cept(z)
        # Zeile 24: Seitenkennung und Kosten, wie in der Zentrale üblich
        k = kosten if kosten is not None else self.kopf.get("kosten", "0,00")
        info = f"{self.name:<12}  {k:>6} S".ljust(40)[:40]
        out += dienstbeginn(24) + fg(3) + text_cept(info) + dienstende()
        return bytes(out)

def lade_seiten(verz):
    seiten = {}
    if not os.path.isdir(verz): return seiten
    for fn in sorted(os.listdir(verz)):
        pfad = os.path.join(verz, fn); name, ext = os.path.splitext(fn)
        if ext == ".txt":
            with open(pfad, encoding="utf-8") as f: inhalt = f.read().split("\n")
            kopf, i = {}, 0
            while i < len(inhalt) and inhalt[i].strip():
                if ":" in inhalt[i]:
                    k, v = inhalt[i].split(":", 1); kopf[k.strip().lower()] = v.strip()
                i += 1
            seiten[name] = Seite(name, kopf, inhalt[i + 1:])
        elif ext == ".cept":                               # fertige CEPT-Bytes, unverändert durchgereicht
            with open(pfad, "rb") as f: roh = f.read()
            s = Seite(name, {"titel": name}, []); s.cept = lambda kosten=None, roh=roh: roh; seiten[name] = s
    return seiten

# ---------------------------------------------------------------- dynamische Seiten
def dyn_ls(zentrale, seite):
    verz = zentrale.ls_verzeichnis
    try:
        eintraege = sorted(os.listdir(verz))
    except OSError as e:
        return [f"{{rot}}Fehler: {e}"]
    zeilen = [f"{{gelb}}{{dh}}VERZEICHNIS", "", f"{{cyan}}{verz[:40]}", ""]
    for e in eintraege[:17]:
        p = os.path.join(verz, e)
        try:
            st = os.stat(p); groesse = st.st_size
            art = "/" if os.path.isdir(p) else ""
            datum = datetime.datetime.fromtimestamp(st.st_mtime).strftime("%d.%m.%y")
        except OSError: groesse, art, datum = 0, "?", ""
        zeilen.append(f"{{weiss}}{(e + art)[:22]:<22} {{gruen}}{groesse:>7} {{cyan}}{datum}")
    if len(eintraege) > 17: zeilen.append(f"{{magenta}}... {len(eintraege) - 17} weitere")
    zeilen += ["", "{gelb}*0# Startseite   # weiter"]
    return zeilen

def dyn_uhr(zentrale, seite):
    jetzt = datetime.datetime.now()
    return ["", "", f"{{gelb}}{{dh}}  {jetzt.strftime('%H:%M:%S')}", "", f"{{weiss}}  {jetzt.strftime('%A, %d. %B %Y')}",
            "", "", "{cyan}  Uhrzeit der Btx-Zentrale", "", "", "", "", "", "", "", "", "", "", "", "", "{gelb}*0# Startseite"]

def dyn_shell(zentrale, seite):
    """Ein Unix-Kommando (aus dem Seitenkopf: kommando: …) als Btx-Seite – im Gast-Container ausführen!"""
    cmd = seite.kopf.get("kommando", "uname -a")
    try:
        aus = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=5).stdout
    except Exception as e:
        aus = f"Fehler: {e}"
    zeilen = [f"{{gelb}}$ {cmd[:38]}", ""]
    zeilen += [f"{{weiss}}{z[:40]}" for z in aus.splitlines()[:20]]
    return zeilen

DYNAMISCH = {"ls": dyn_ls, "uhr": dyn_uhr, "shell": dyn_shell}

# ---------------------------------------------------------------- Sitzung
STERN, RAUTE = 0x13, 0x1c          # Btx-Tasten * und # auf der Leitung

class Sitzung:
    def __init__(self, zentrale, lesen, schreiben, name="?"):
        self.z, self.lesen, self.schreiben, self.name = zentrale, lesen, schreiben, name
        self.eingabe, self.aktiv, self.aktuell = None, True, None

    def log(self, *a): print(f"[{self.name}]", *a, flush=True)

    def sende(self, daten):
        if self.z.tempo:                                        # TCP/stdio: 1200 Bd nachbilden
            for i in range(0, len(daten), 12):
                self.schreiben(daten[i:i + 12]); time.sleep(12 / (self.z.tempo / 10))
        else:
            self.schreiben(daten)

    def zeige(self, name):
        name = self.z.alias.get(name, name)
        seite = self.z.seiten.get(name)
        if seite is None:
            self.dienst(f"Seite {name} nicht vorhanden"); self.log("unbekannt:", name); return
        if "dynamisch" in seite.kopf and seite.kopf["dynamisch"] in DYNAMISCH:
            zeilen = DYNAMISCH[seite.kopf["dynamisch"]](self.z, seite)
            seite = Seite(seite.name, seite.kopf, zeilen)
        self.aktuell = seite
        self.log("Seite", name, f"({seite.titel})")
        self.sende(seite.cept())

    def dienst(self, text):
        self.sende(dienstbeginn(24) + fg(1) + text_cept(text.ljust(40)[:40]) + dienstende())

    def echo(self, text):
        self.sende(dienstbeginn(24) + fg(7) + text_cept(text.ljust(40)[:40]) + dienstende())

    def taste(self, b):
        ch = chr(b)
        if b == STERN or ch == "*":
            self.eingabe = ""; self.echo("*"); return
        if b == RAUTE or ch == "#":
            if self.eingabe is None:                                # # allein: nächste Seite
                if self.aktuell and self.aktuell.naechste: self.zeige(self.aktuell.naechste)
                else: self.dienst("keine Folgeseite")
                return
            wahl = self.eingabe.strip().lower(); self.eingabe = None
            if wahl == "": wahl = self.z.start
            elif wahl == "09" and self.aktuell: wahl = self.aktuell.name
            self.zeige(wahl); return
        if self.eingabe is not None:
            if b in (0x08, 0x7f): self.eingabe = self.eingabe[:-1]
            elif 0x20 <= b < 0x7f: self.eingabe += ch
            self.echo("*" + self.eingabe); return
        if ch.isdigit() and self.aktuell and ch in self.aktuell.wahl:   # Kurzwahl
            self.zeige(self.aktuell.wahl[ch])

    def lauf(self):
        self.log("Verbindung")
        self.zeige(self.z.start)
        try:
            while self.aktiv:
                daten = self.lesen()
                if not daten: break
                for b in daten: self.taste(b)
        except (OSError, ValueError) as e:
            self.log("Ende:", e)
        self.log("getrennt")

# ---------------------------------------------------------------- Zentrale
class Zentrale:
    def __init__(self, args):
        self.seitenverz, self.start, self.ls_verzeichnis = args.seiten, args.start, args.ls_verzeichnis
        self.tempo = args.tempo
        self.seiten = lade_seiten(self.seitenverz)
        self.alias = {"ls": "55", "uhr": "77", "mupid": "1", "ccc": "3"}
        print(f"Seiten geladen: {', '.join(sorted(self.seiten)) or 'keine'}", flush=True)
        if self.start not in self.seiten: print(f"WARNUNG: Startseite {self.start} fehlt", flush=True)

    def neu_laden(self): self.seiten = lade_seiten(self.seitenverz)

def seriell_betrieb(z, port, baud):
    import serial
    while True:
        try:
            with serial.Serial(port, baud, bytesize=8, parity="N", stopbits=1, timeout=1) as s:
                print(f"seriell: {port} {baud} 8N1", flush=True)
                def lesen():
                    while True:
                        d = s.read(1)
                        if d: return d
                def schreiben(d): s.write(d); s.flush()
                Sitzung(z, lesen, schreiben, port).lauf()
        except serial.SerialException as e:
            print("seriell:", e, "- neuer Versuch in 3 s", flush=True); time.sleep(3)

def tcp_betrieb(z, port):
    srv = socket.socket(); srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("", port)); srv.listen(4); print(f"TCP: Port {port}", flush=True)
    while True:
        c, adr = srv.accept()
        def lauf(c=c, adr=adr):
            with c:
                Sitzung(z, lambda: c.recv(64), lambda d: c.sendall(d), f"{adr[0]}:{adr[1]}").lauf()
        threading.Thread(target=lauf, daemon=True).start()

def stdio_betrieb(z):
    import tty, termios
    fd = sys.stdin.fileno(); alt = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        Sitzung(z, lambda: os.read(fd, 64), lambda d: (os.write(sys.stdout.fileno(), d), None)[1], "stdio").lauf()
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, alt)

def main():
    p = argparse.ArgumentParser(description="Btx-Zentrale für MUPID und CEPT-Terminals")
    p.add_argument("--seriell", metavar="PORT", help="serieller Port, z. B. /dev/ttyUSB0")
    p.add_argument("--baud", type=int, default=1200)
    p.add_argument("--tcp", type=int, metavar="PORT", help="TCP-Server (Test, Kasten-Brücke)")
    p.add_argument("--stdio", action="store_true", help="Test im Terminal (Strg+C beendet)")
    p.add_argument("--seiten", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "seiten"))
    p.add_argument("--start", default="0", help="Startseite (Vorgabe 0)")
    p.add_argument("--ls-verzeichnis", default=os.path.expanduser("~"), help="Verzeichnis für Seite *ls#")
    p.add_argument("--tempo", type=int, default=0, help="Bd-Nachbildung für TCP/stdio, z. B. 1200 (0 = ungebremst)")
    args = p.parse_args()
    z = Zentrale(args)
    if args.seriell: seriell_betrieb(z, args.seriell, args.baud)
    elif args.tcp: tcp_betrieb(z, args.tcp)
    elif args.stdio: stdio_betrieb(z)
    else: p.print_help()

if __name__ == "__main__":
    try: main()
    except KeyboardInterrupt: print()
