#!/usr/bin/env bash
# =============================================================================
#  telegraph-kiosk.sh — Medion Akoya E3216 (Ubuntu 24.04) als Telegraphen-Terminal
#  RCCW · OE6ZNG · Rev A
#
#  Macht aus dem Notebook ein Kiosk-Gerät: Autologin des Benutzers "telegraph",
#  Wayland-Kiosk (cage) mit Google Chrome im Vollbild, lokaler Webserver für die
#  Emulationen, WebSerial-Rechte, kein Standby, kein Sperrbildschirm.
#
#  Aufruf (im entpackten Ordner, die HTML-Dateien liegen in ./www):
#    sudo ./telegraph-kiosk.sh <rolle> [optionen]
#
#  Rollen:   zeiger   Zeigertelegraph (zeigertelegraph.html)
#            la100    Blattschreiber   (la100.html)
#            hughes   Hughes-Typendrucker (hughes.html)
#            ferndrucker  Hoffmann/Siemens-Ferndrucker (ferndrucker.html)
#            btx      Bildschirmtext-Terminal, MUPID-artig (btx.html)
#            lorenz   Lorenz-Fernschreiber Lo15, ITA2 50 Bd (lorenz.html)
#            vt52     Bildschirmterminal DEC VT52 (vt52.html)
#            auswahl  Startseite mit allen Emulationen
#
#  Optionen: --kasten URL        WebSocket des Kastens   (Vorgabe ws://perflex-telegraph.local:81/<rolle>)
#            --verbindung ART    wlan | seriell | keine  (Vorgabe keine)
#            --name HOSTNAME     Rechnername setzen, z. B. telegraph-zeiger
#            --offline           automatische Updates aussetzen (für die Veranstaltung)
#            --entfernen         Kiosk-Betrieb abschalten (Benutzer und Dateien bleiben)
#
#  Wartung am Gerät:  Strg+Alt+F3 → als normaler Benutzer anmelden →
#                     sudo telegraph-kiosk status | rolle <rolle> | aus | an | neustart
# =============================================================================
set -euo pipefail

KIOSK_USER=telegraph
BASIS=/opt/telegraph
WWW=$BASIS/www
CONF=/etc/telegraph.conf
PORT=8080
QUELLE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# beim Rollenwechsel aus /opt/telegraph heraus die dort aufbewahrten Seiten verwenden
SRC_WWW="$QUELLE/www"; [[ "$QUELLE" == "$BASIS" ]] && SRC_WWW="$BASIS/www-quelle"

rot()  { printf '\e[31m%s\e[0m\n' "$*"; }
gruen(){ printf '\e[32m%s\e[0m\n' "$*"; }
info() { printf '\e[36m==>\e[0m %s\n' "$*"; }
abbruch(){ rot "FEHLER: $*"; exit 1; }

[[ $EUID -eq 0 ]] || abbruch "Bitte mit sudo starten."

# ---------- Argumente ----------
ROLLE="${1:-}"; shift || true
KASTEN=""
VERBINDUNG="keine"
NEUER_NAME=""
OFFLINE=0
ENTFERNEN=0
[[ "$ROLLE" == "--entfernen" ]] && { ENTFERNEN=1; ROLLE=""; }
while [[ $# -gt 0 ]]; do
  case "$1" in
    --kasten)     KASTEN="$2"; shift 2 ;;
    --verbindung) VERBINDUNG="$2"; shift 2 ;;
    --name)       NEUER_NAME="$2"; shift 2 ;;
    --offline)    OFFLINE=1; shift ;;
    --entfernen)  ENTFERNEN=1; shift ;;
    *) abbruch "Unbekannte Option: $1" ;;
  esac
done

datei_fuer_rolle(){
  case "$1" in
    zeiger)  echo zeigertelegraph.html ;;
    la100)   echo la100.html ;;
    hughes)  echo hughes.html ;;
    ferndrucker) echo ferndrucker.html ;;
    btx)     echo btx.html ;;
    lorenz)  echo lorenz.html ;;
    vt52)    echo vt52.html ;;
    auswahl) echo index.html ;;
    *) return 1 ;;
  esac
}

# ---------- Abschalten ----------
gdm_autologin(){   # $1 = on|off
  local f=/etc/gdm3/custom.conf
  [[ -f $f ]] || abbruch "$f fehlt — ist GDM der Anmeldemanager?"
  [[ -f $f.vor-telegraph ]] || cp "$f" "$f.vor-telegraph"
  sed -i '/^[#[:space:]]*AutomaticLoginEnable[[:space:]]*=/d; /^[#[:space:]]*AutomaticLogin[[:space:]]*=/d' "$f"
  if [[ $1 == on ]]; then
    sed -i "/^\[daemon\]/a AutomaticLoginEnable=true\nAutomaticLogin=$KIOSK_USER" "$f"
  fi
}

if [[ $ENTFERNEN -eq 1 ]]; then
  info "Kiosk-Betrieb wird abgeschaltet"
  gdm_autologin off
  systemctl disable --now telegraph-www.service 2>/dev/null || true
  rm -f /usr/share/wayland-sessions/telegraph.desktop
  rm -f /etc/systemd/logind.conf.d/50-telegraph.conf
  systemctl unmask sleep.target suspend.target hibernate.target hybrid-sleep.target 2>/dev/null || true
  systemctl enable apt-daily.timer apt-daily-upgrade.timer 2>/dev/null || true
  snap refresh --unhold 2>/dev/null || true
  gruen "Erledigt. Nach dem Neustart erscheint wieder die normale Anmeldung."
  exit 0
fi

DATEI="$(datei_fuer_rolle "$ROLLE")" || abbruch "Rolle fehlt oder unbekannt. Erlaubt: zeiger la100 hughes ferndrucker btx lorenz vt52 auswahl"
KASTEN="${KASTEN:-ws://perflex-telegraph.local:81/$ROLLE}"   # ein Pfad je Rolle, damit der Kasten die Gegenstellen unterscheidet
[[ $VERBINDUNG =~ ^(wlan|seriell|keine)$ ]] || abbruch "--verbindung muss wlan, seriell oder keine sein"

# ---------- Prüfungen ----------
. /etc/os-release
[[ "${ID:-}" == ubuntu ]] || rot "Warnung: getestet für Ubuntu 24.04, gefunden: ${PRETTY_NAME:-unbekannt}"
[[ "$(dpkg --print-architecture)" == amd64 ]] || abbruch "Google Chrome gibt es nur für amd64."
ls "$SRC_WWW"/*.html >/dev/null 2>&1 || abbruch "Keine HTML-Dateien in $SRC_WWW gefunden."

# ---------- Pakete ----------
info "Pakete installieren (cage, Webserver, mDNS, SSH)"
export DEBIAN_FRONTEND=noninteractive
apt-get update -q
apt-get install -y -q cage python3 avahi-daemon libnss-mdns openssh-server wget ca-certificates

if ! command -v google-chrome >/dev/null; then
  info "Google Chrome installieren (WebSerial funktioniert im Snap-Chromium nur eingeschränkt)"
  tmp=$(mktemp -d)
  wget -q -O "$tmp/chrome.deb" https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb
  apt-get install -y -q "$tmp/chrome.deb"
  rm -rf "$tmp"
fi

# ---------- Benutzer ----------
if ! id "$KIOSK_USER" >/dev/null 2>&1; then
  info "Benutzer $KIOSK_USER anlegen"
  useradd -m -s /bin/bash -c "Telegraphen-Kiosk" "$KIOSK_USER"
  # zufälliges Passwort: Anmeldung erfolgt nur per Autologin
  echo "$KIOSK_USER:$(head -c 24 /dev/urandom | base64)" | chpasswd
fi
usermod -aG dialout,audio,video,plugdev "$KIOSK_USER"   # dialout = WebSerial-Zugriff auf /dev/ttyACM*, /dev/ttyUSB*

# ---------- Webseiten und lokaler Webserver ----------
info "Emulationen nach $WWW kopieren"
install -d -m 755 "$WWW"
install -m 644 "$SRC_WWW"/*.html "$WWW"/
if [[ ! -f "$SRC_WWW/index.html" ]]; then
  {
    echo '<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
    echo '<title>Telegraphen-Terminal</title><style>body{margin:0;min-height:100vh;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px;background:#1b1712;color:#eadcbc;font-family:Georgia,serif}'
    echo 'a{display:block;width:min(520px,90vw);padding:22px;border-radius:8px;text-align:center;font-size:24px;color:#2a1a08;text-decoration:none;background:linear-gradient(#f3d892,#d4a84b)}</style></head><body><h1>Telegraphen-Terminal</h1>'
    for f in "$WWW"/*.html; do
      b=$(basename "$f"); [[ $b == index.html ]] && continue
      t=$(grep -o -m1 '<title>[^<]*' "$f" | sed 's/<title>//')
      echo "<a href=\"$b\">${t:-$b}</a>"
    done
    echo '</body></html>'
  } > "$WWW/index.html"
fi
[[ -f "$WWW/$DATEI" ]] || rot "Hinweis: $DATEI fehlt noch — das Gerät startet trotzdem, zeigt aber einen Fehler. Datei später nach $WWW kopieren."

cat > /etc/systemd/system/telegraph-www.service <<EOF
[Unit]
Description=Telegraphen-Emulationen (lokaler Webserver, nur localhost)
After=network.target

[Service]
ExecStart=/usr/bin/python3 -m http.server $PORT --bind 127.0.0.1 --directory $WWW
User=nobody
Group=nogroup
Restart=always

[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload
systemctl enable --now telegraph-www.service

# ---------- Konfiguration ----------
url_kodieren(){ python3 -c 'import sys,urllib.parse;print(urllib.parse.quote(sys.argv[1],safe=""))' "$1"; }
cat > "$CONF" <<EOF
# Telegraphen-Kiosk — wird von /opt/telegraph/kiosk.sh gelesen
ROLLE=$ROLLE
DATEI=$DATEI
VERBINDUNG=$VERBINDUNG
KASTEN=$KASTEN
START_URL="http://localhost:$PORT/$DATEI?verbindung=$VERBINDUNG&kasten=$(url_kodieren "$KASTEN")"
EOF
chmod 644 "$CONF"

# ---------- Kiosk-Sitzung ----------
info "Kiosk-Sitzung (cage + Chrome) einrichten"
cat > "$BASIS/kiosk.sh" <<'EOF'
#!/usr/bin/env bash
# Startet Chrome im Vollbild-Kiosk unter dem Wayland-Kompositor cage.
. /etc/telegraph.conf
# auf den lokalen Webserver warten
for _ in $(seq 1 50); do
  python3 - <<'PY' && break
import urllib.request,sys
try: urllib.request.urlopen("http://localhost:8080/", timeout=0.5)
except Exception: sys.exit(1)
PY
  sleep 0.2
done
# nach einem harten Ausschalten keine „Wiederherstellen?"-Leiste
PREF="$HOME/.config/telegraph-chrome/Default/Preferences"
[[ -f $PREF ]] && sed -i 's/"exited_cleanly":false/"exited_cleanly":true/; s/"exit_type":"[^"]*"/"exit_type":"Normal"/' "$PREF"

exec cage -s -- google-chrome \
  --ozone-platform=wayland \
  --user-data-dir="$HOME/.config/telegraph-chrome" \
  --kiosk --start-fullscreen \
  --no-first-run --no-default-browser-check \
  --noerrdialogs --disable-infobars --disable-session-crashed-bubble \
  --disable-translate --disable-features=Translate,TouchpadOverscrollHistoryNavigation \
  --overscroll-history-navigation=0 --disable-pinch \
  --autoplay-policy=no-user-gesture-required \
  --password-store=basic \
  --check-for-update-interval=31536000 \
  "$START_URL"
EOF
chmod 755 "$BASIS/kiosk.sh"

install -d /usr/share/wayland-sessions
cat > /usr/share/wayland-sessions/telegraph.desktop <<EOF
[Desktop Entry]
Name=Telegraphen-Kiosk
Comment=Emulation im Vollbild (cage + Chrome)
Exec=$BASIS/kiosk.sh
Type=Application
DesktopNames=telegraph
EOF

# Sitzung für den Kiosk-Benutzer festlegen
install -d /var/lib/AccountsService/users
cat > "/var/lib/AccountsService/users/$KIOSK_USER" <<EOF
[User]
Session=telegraph
XSession=telegraph
SystemAccount=false
EOF
systemctl restart accounts-daemon 2>/dev/null || true

gdm_autologin on

# ---------- Kein Standby, Deckel egal ----------
info "Standby, Ruhezustand und Deckelschalter deaktivieren"
systemctl mask sleep.target suspend.target hibernate.target hybrid-sleep.target >/dev/null
install -d /etc/systemd/logind.conf.d
cat > /etc/systemd/logind.conf.d/50-telegraph.conf <<EOF
[Login]
HandleLidSwitch=ignore
HandleLidSwitchExternalPower=ignore
HandleLidSwitchDocked=ignore
IdleAction=ignore
EOF

# ---------- Rechnername ----------
if [[ -n $NEUER_NAME ]]; then
  info "Rechnername: $NEUER_NAME"
  hostnamectl set-hostname "$NEUER_NAME"
  sed -i "s/^127\.0\.1\.1.*/127.0.1.1\t$NEUER_NAME/" /etc/hosts
fi

# ---------- Updates während der Veranstaltung aussetzen ----------
if [[ $OFFLINE -eq 1 ]]; then
  info "Automatische Updates ausgesetzt (rückgängig mit --entfernen)"
  systemctl disable --now apt-daily.timer apt-daily-upgrade.timer >/dev/null 2>&1 || true
  snap refresh --hold >/dev/null 2>&1 || true
fi

# ---------- Wartungsbefehl ----------
cat > /usr/local/sbin/telegraph-kiosk <<EOF
#!/usr/bin/env bash
# Wartung des Telegraphen-Kiosks
set -e
[[ \$EUID -eq 0 ]] || { echo "Bitte mit sudo."; exit 1; }
case "\${1:-status}" in
  status)   cat $CONF; systemctl --no-pager -l status telegraph-www.service | head -5 ;;
  rolle)    exec "$BASIS/telegraph-kiosk.sh" "\$2" "\${@:3}" ;;
  aus)      exec "$BASIS/telegraph-kiosk.sh" --entfernen ;;
  an)       sed -i '/^AutomaticLogin/d' /etc/gdm3/custom.conf
            sed -i "/^\[daemon\]/a AutomaticLoginEnable=true\nAutomaticLogin=$KIOSK_USER" /etc/gdm3/custom.conf
            echo "Autologin wieder an — Neustart mit: sudo reboot" ;;
  neustart) loginctl terminate-user $KIOSK_USER || true; systemctl restart gdm3 ;;
  *) echo "Aufruf: sudo telegraph-kiosk status | rolle <zeiger|la100|hughes|ferndrucker|btx|lorenz|vt52|auswahl> [optionen] | aus | an | neustart" ;;
esac
EOF
chmod 755 /usr/local/sbin/telegraph-kiosk
# Skript und Seiten für spätere Rollenwechsel aufbewahren
if [[ "$QUELLE" != "$BASIS" ]]; then
  install -m 755 "$QUELLE/telegraph-kiosk.sh" "$BASIS/telegraph-kiosk.sh"
  install -d "$BASIS/www-quelle"; install -m 644 "$SRC_WWW"/*.html "$BASIS/www-quelle/"
fi

echo
gruen "Fertig: Rolle »$ROLLE« ($DATEI), Verbindung $VERBINDUNG, Kasten $KASTEN"
echo "  Start-URL:   $(. $CONF; echo "$START_URL")"
echo "  Neustart:    sudo reboot   → das Gerät startet direkt in die Emulation"
echo "  Wartung:     Strg+Alt+F3, als normaler Benutzer anmelden, sudo telegraph-kiosk …"
echo "  Fernzugang:  ssh <benutzer>@$(hostname).local"
