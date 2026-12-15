#!/bin/bash
# Instalacja mikroskopu na Raspberry Pi OS Lite. Uruchom jako zwykły użytkownik:  bash instaluj.sh
set -euo pipefail

if [ "$(id -u)" = 0 ]; then
  echo "Uruchom bez sudo (skrypt sam o nie poprosi)."; exit 1
fi
KAT="$(cd "$(dirname "$0")" && pwd)"
KTO="$(id -un)"

sudo apt update
sudo apt install -y --no-install-recommends python3-picamera2 python3-evdev python3-gpiozero python3-lgpio python3-pil
sudo usermod -aG video,render,input,gpio "$KTO"

# Przytrzymanie przycisku zdjęcia wyłącza Pi, więc użytkownik musi móc to zrobić bez hasła
echo "$KTO ALL=(root) NOPASSWD: /usr/sbin/poweroff" | sudo tee /etc/sudoers.d/mikroskop >/dev/null
sudo chmod 440 /etc/sudoers.d/mikroskop

mkdir -p "$HOME/mikroskop"
[ "$KAT" = "$HOME/mikroskop" ] || cp "$KAT/mikroskop.py" "$HOME/mikroskop/"

# Ekran: stałe 1080p60, bez wygaszania i bez kursora konsoli
CMD=/boot/firmware/cmdline.txt
[ -f "$CMD" ] || CMD=/boot/cmdline.txt
if ! grep -q "consoleblank=0" "$CMD"; then
  sudo cp "$CMD" "$CMD.kopia"
  sudo sed -i '1 s/$/ consoleblank=0 vt.global_cursor_default=0 video=HDMI-A-1:1920x1080@60/' "$CMD"
fi

sudo tee /etc/systemd/system/mikroskop.service >/dev/null <<EOF
[Unit]
Description=Mikroskop do lutowania (podglad HDMI)
Conflicts=getty@tty1.service
After=getty@tty1.service

[Service]
User=$KTO
SupplementaryGroups=video render input gpio
ExecStart=/usr/bin/python3 $HOME/mikroskop/mikroskop.py
Restart=on-failure
RestartSec=2

[Install]
WantedBy=multi-user.target
EOF
sudo systemctl daemon-reload
sudo systemctl enable mikroskop.service
echo "Gotowe. Uruchom ponownie:  sudo reboot"
