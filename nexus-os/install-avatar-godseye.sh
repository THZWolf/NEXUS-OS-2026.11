#!/bin/bash
# Instala/finaliza o Avatar 3D e o God's Eye View no NEXUS OS (executar como root).
#
# Uso (na VM, a partir da raiz do repositório):
#   sudo bash nexus-os/install-avatar-godseye.sh
set -euo pipefail

SRC="$(cd "$(dirname "$0")" && pwd)"
if [ "$(id -u)" -ne 0 ]; then
  echo "execute como root: sudo bash $0" >&2
  exit 1
fi
if [ ! -f "$SRC/avatar/three.module.js" ]; then
  echo "avatar/three.module.js ausente em $SRC" >&2
  exit 1
fi

echo "==> parando serviços antigos"
systemctl stop nexus-avatar.service open-eye.service >/dev/null 2>&1 || true

echo "==> instalando aplicativo do avatar"
rm -rf /opt/nexus-os/avatar/nexus_avatar /opt/nexus-os/avatar/js
install -d -m 0755 /opt/nexus-os/avatar/nexus_avatar /opt/nexus-os/avatar/js
install -m 0644 \
  "$SRC/avatar/index.html" "$SRC/avatar/app.js" "$SRC/avatar/styles.css" \
  "$SRC/avatar/three.module.js" "$SRC/avatar/nexus-avatar.svg" \
  /opt/nexus-os/avatar/
install -m 0644 "$SRC/avatar/nexus_avatar/"*.py /opt/nexus-os/avatar/nexus_avatar/
install -m 0644 "$SRC/avatar/js/"*.js /opt/nexus-os/avatar/js/
install -m 0755 "$SRC/avatar/server.py" /opt/nexus-os/avatar/server.py

echo "==> instalando servidor do globo 3D"
install -m 0755 "$SRC/godseye/server.py" /opt/nexus-os/godseye-server.py
install -d -m 0755 /var/lib/nexus-os /var/lib/nexus-os/godseye
if [ ! -f /var/lib/nexus-os/godseye/dist/index.html ]; then
  if [ ! -f /home/Salles/gods-eye-view/dist/index.html ]; then
    echo "build do God's Eye não encontrado em /home/Salles/gods-eye-view/dist" >&2
    exit 1
  fi
  echo "==> copiando build do God's Eye"
  install -d -m 0755 /var/lib/nexus-os/godseye/dist
  cp -a /home/Salles/gods-eye-view/dist/. /var/lib/nexus-os/godseye/dist/
else
  echo "==> build do God's Eye já presente"
fi
install -d -m 0750 -o Salles -g Salles /var/lib/nexus-os/avatar
chown -R Salles:Salles /var/lib/nexus-os

echo "==> instalando unidades systemd"
install -m 0644 "$SRC/systemd/nexus-avatar.service" /etc/systemd/system/nexus-avatar.service
install -m 0644 "$SRC/systemd/open-eye.service" /etc/systemd/system/open-eye.service
systemctl daemon-reload
systemctl enable nexus-avatar.service open-eye.service >/dev/null

echo "==> instalando ícones, lançadores e atalhos"
install -d -m 0755 /usr/share/nexus
install -m 0644 "$SRC/avatar/nexus-avatar.svg" "$SRC/godseye/nexus-gods-eye.svg" /usr/share/nexus/
install -m 0755 "$SRC/launchers/nexus-avatar" "$SRC/launchers/nexus-gods-eye" \
  "$SRC/launchers/nexus-dashboard" "$SRC/launchers/nexus-doctor" /usr/local/bin/
install -m 0644 "$SRC/launchers/nexus-avatar.desktop" /usr/share/applications/nexus-avatar.desktop
install -m 0644 "$SRC/launchers/gods-eye-view.desktop" /usr/share/applications/gods-eye-view.desktop
install -m 0644 "$SRC/launchers/nexus-os.desktop" /usr/share/applications/nexus-os.desktop
install -m 0755 "$SRC/launchers/nexus-avatar.desktop" "/home/Salles/Desktop/Avatar NEXUS.desktop"
install -m 0755 "$SRC/launchers/gods-eye-view.desktop" "/home/Salles/Desktop/God's Eye View.desktop"
install -m 0755 "$SRC/launchers/nexus-os.desktop" "/home/Salles/Desktop/NEXUS OS.desktop"
chown Salles:Salles "/home/Salles/Desktop/Avatar NEXUS.desktop" \
  "/home/Salles/Desktop/God's Eye View.desktop" "/home/Salles/Desktop/NEXUS OS.desktop"
if command -v update-desktop-database >/dev/null 2>&1; then
  update-desktop-database /usr/share/applications >/dev/null 2>&1 || true
fi
if command -v runuser >/dev/null 2>&1; then
  runuser -u Salles -- env DISPLAY=:0 XAUTHORITY=/home/Salles/.Xauthority \
    DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus \
    gio set "/home/Salles/Desktop/Avatar NEXUS.desktop" metadata::trusted true >/dev/null 2>&1 || true
  runuser -u Salles -- env DISPLAY=:0 XAUTHORITY=/home/Salles/.Xauthority \
    DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus \
    gio set "/home/Salles/Desktop/God's Eye View.desktop" metadata::trusted true >/dev/null 2>&1 || true
  runuser -u Salles -- env DISPLAY=:0 XAUTHORITY=/home/Salles/.Xauthority \
    DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus \
    gio set "/home/Salles/Desktop/NEXUS OS.desktop" metadata::trusted true >/dev/null 2>&1 || true
fi

echo "==> integrando ao dashboard do NEXUS OS"
python3 "$SRC/patch-dashboard-3d.py"

echo "==> atualizando o guia do usuário"
if ! grep -q "AVATAR 3D E GOD'S EYE" /home/Salles/LEIA-ME-NEXUS.txt 2>/dev/null; then
  cat >> /home/Salles/LEIA-ME-NEXUS.txt <<'GUIDE'

================================================================
AVATAR 3D E GOD'S EYE
================================================================
Avatar NEXUS (IA local)
  - Abra pelo ícone "Avatar NEXUS" na área de trabalho ou no menu.
  - Endereço: http://127.0.0.1:8766
  - Conversa com o modelo qwen2.5:0.5b via Ollama, 100% offline.
  - A primeira resposta pode demorar ~20-60 s enquanto o modelo carrega.
  - O botão "Voz" lê as respostas em voz alta (quando disponível).
  - O histórico fica apenas em /var/lib/nexus-os/avatar/events.jsonl.

God's Eye View 3D
  - Abra pelo ícone "God's Eye View" na área de trabalho.
  - Endereço: http://127.0.0.1:3001
  - Globo 3D local (Cesium). Use um app 3D por vez em 2 GB de RAM.

Dashboard NEXUS
  - Abra pelo ícone "NEXUS OS" na área de trabalho.
  - Endereço: http://127.0.0.1:8766/dashboard
  - Mostra RAM, disco, uptime, serviços e diagnóstico ao vivo.

Serviços e diagnóstico
  - systemctl status nexus-avatar open-eye
  - journalctl -u nexus-avatar -n 40 --no-pager
  - journalctl -u open-eye -n 40 --no-pager
  - Diagnóstico completo: nexus-doctor
  - Corrigir serviços com root: sudo nexus-doctor --fix
  - Para reiniciar: sudo systemctl restart nexus-avatar open-eye
GUIDE
  chown Salles:Salles /home/Salles/LEIA-ME-NEXUS.txt
fi

echo "==> iniciando serviços"
systemctl restart nexus-avatar.service open-eye.service
for _ in $(seq 1 40); do
  if curl -sf --max-time 1 http://127.0.0.1:8766/health >/dev/null 2>&1 \
     && curl -sf --max-time 1 http://127.0.0.1:3001/health >/dev/null 2>&1; then
    break
  fi
  sleep 0.5
done

echo
echo "==> estado final"
systemctl is-enabled nexus-avatar.service open-eye.service
systemctl is-active nexus-avatar.service open-eye.service
echo "avatar: $(curl -s --max-time 2 http://127.0.0.1:8766/health || echo FALHOU)"
echo "globo:  $(curl -s --max-time 2 http://127.0.0.1:3001/health || echo FALHOU)"
ss -ltnp 2>/dev/null | grep -E ':8766|:3001' || true
