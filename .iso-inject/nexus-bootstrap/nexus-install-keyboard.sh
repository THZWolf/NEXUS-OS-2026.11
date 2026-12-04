#!/bin/sh
# nexus-install-keyboard.sh — Comandos para digitar na VM NEXUS-NEW via teclado.
#
# Este script contem os comandos que devem ser digitados (via keyboardputstring)
# na VM NEXUS-NEW apos o boot pela ISO para instalar o NEXUS OS em disco vazio.
#
# Uso: Copie cada bloco para a VM e pressione Enter após cada um.
#
# Exemplo de uso com VBoxManage:
#   VBoxManage keyboardputstring NEXUS-NEW "comando aqui"

set -eu

echo "=== NEXUS OS - Comandos de Instalacao via Teclado ==="
echo ""
echo "1. Apos o boot da ISO, logar como root (ou usuario live)."
echo "2. Digitar os comandos abaixo na ordem."
echo ""

cat <<'EOF'
# Bloco 1: Montar o CDROM e iniciar instalacao
mount /dev/cdrom /mnt 2>/dev/null || mount /dev/sr0 /mnt 2>/dev/null || true
ls /mnt/
echo "---"
sh /mnt/nexus-os/bootstrap/nexus-autoinstall.sh /dev/sda
EOF

echo ""
echo "=== Fim dos comandos ==="
echo ""
echo "Depois da instalacao, reiniciar a VM para bootar no NEXUS OS."
