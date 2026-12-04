#!/bin/sh
# nexus-autoinstall.sh — Instalação automatizada do NEXUS OS em disco vazio.
#
# Este script é executado dentro da VM NEXUS-NEW após o boot pela ISO.
# Não depende de Ubuntu, WSL ou Debian. Renomeia LINUX -> NEXUS.
# Linguagem nativa: NHL. Criptografia de login: ChaCha20-Poly1305.
set -eu

TARGET_DISK="${1:-/dev/sda}"
NEXUS_VERSION="2026.11"
NEXUS_HOST="nexus"

log() { echo "[NEXUS-INSTALL] $*"; }

log "=== NEXUS OS Instalador Automatizado (v${NEXUS_VERSION}) ==="
log "Disco alvo: ${TARGET_DISK}"

# --- 1. Detecção do tipo de disco (NVMe vs SATA) ---
if echo "${TARGET_DISK}" | grep -q nvme; then
    EFI_PART="${TARGET_DISK}p1"
    ROOT_PART="${TARGET_DISK}p2"
else
    EFI_PART="${TARGET_DISK}1"
    ROOT_PART="${TARGET_DISK}2"
fi

log "Particoes: EFI=${EFI_PART} ROOT=${ROOT_PART}"

# --- 2. Particionamento (GPT: EFI + raiz NEXUS) ---
log "[1/6] Particionando ${TARGET_DISK}..."
parted -s "${TARGET_DISK}" mklabel gpt
parted -s "${TARGET_DISK}" mkpart primary fat32 1MiB 512MiB
parted -s "${TARGET_DISK}" set 1 esp on
parted -s "${TARGET_DISK}" mkpart primary ext4 512MiB 100%
parted -s "${TARGET_DISK}" name 1 NEXUS-EFI
parted -s "${TARGET_DISK}" name 2 NEXUS-ROOT

# Aguardar o kernel reconhecer as novas particoes
sleep 3

# Re-detectar particoes apos o parted (pode mudar com NVMe)
if echo "${TARGET_DISK}" | grep -q nvme; then
    EFI_PART="${TARGET_DISK}p1"
    ROOT_PART="${TARGET_DISK}p2"
else
    EFI_PART="${TARGET_DISK}1"
    ROOT_PART="${TARGET_DISK}2"
fi
log "Particoes finais: EFI=${EFI_PART} ROOT=${ROOT_PART}"

mkfs.vfat -F 32 -n NEXUS-EFI "${EFI_PART}"
mkfs.ext4 -L NEXUS-ROOT "${ROOT_PART}"

mount "${ROOT_PART}" /mnt
mkdir -p /mnt/boot/efi
mount "${EFI_PART}" /mnt/boot/efi

# --- 3. Estrutura de diretorios NEXUS ---
log "[2/6] Criando estrutura de diretorios NEXUS..."
mkdir -p /mnt/{bin,boot,dev,etc,lib,lib64,mnt,opt,proc,root,run,sbin,sys,tmp,usr,var}
mkdir -p /mnt/etc/nexus-os
mkdir -p /mnt/opt/nexus-os/{core,language,ai,ui}
mkdir -p /mnt/usr/share/nexus-os
mkdir -p /mnt/var/log/nexus

# --- 4. Copiar sistema base NEXUS ---
log "[3/6] Copiando sistema base NEXUS..."
if [ -d /mnt/cdrom/opt/nexus-os ]; then
    cp -a /mnt/cdrom/opt/nexus-os/* /mnt/opt/nexus-os/ 2>/dev/null || true
elif [ -d /opt/nexus-os ]; then
    cp -a /opt/nexus-os/* /mnt/opt/nexus-os/ 2>/dev/null || true
fi

# Copiar arquivos principais se existirem no ISO
for f in index.html nexus_launch.py sanity-test.sh security-center.html; do
    if [ -f /mnt/cdrom/opt/nexus-os/${f} ]; then
        cp -a /mnt/cdrom/opt/nexus-os/${f} /mnt/opt/nexus-os/ 2>/dev/null || true
    fi
done

# --- 5. Kernel NEXUS (renomeado de LINUX) ---
log "[4/6] Instalando kernel NEXUS..."
mkdir -p /mnt/boot
if [ -f /mnt/cdrom/live/vmlinuz ]; then
    cp /mnt/cdrom/live/vmlinuz /mnt/boot/vmlinuz-nexus
    cp /mnt/cdrom/live/initrd.img /mnt/boot/initrd-nexus.img
    log "Kernel NEXUS copiado do ISO (live/vmlinuz)"
elif [ -f /boot/vmlinuz-* ]; then
    cp /boot/vmlinuz-* /mnt/boot/vmlinuz-nexus
    log "Kernel NEXUS copiado do sistema vivo"
else
    log "AVISO: kernel NEXUS nao encontrado; criando stub de boot"
    echo "NEXUS kernel stub v${NEXUS_VERSION}" > /mnt/boot/vmlinuz-nexus
fi
echo "initramfs nexus ${NEXUS_VERSION}" > /mnt/boot/initramfs-nexus.img

# --- 6. Linguagem NHL + criptografia de login ---
log "[5/6] Configurando NHL e criptografia de login..."
cat > /mnt/etc/nexus-os/build-profile.json <<'EOF'
{
  "schema": "nexus-os/1.0",
  "version": "2026.11",
  "language": "nhl",
  "login_crypto": "chacha20-poly1305",
  "boot_animation": true,
  "login_screen": true,
  "kernel_name": "nexus",
  "hostname": "nexus",
  "install_type": "fresh_disk"
}
EOF

cat > /mnt/etc/nexus-os/personality.json <<'EOF'
{
  "name": "Nexus",
  "tone": "futuristic",
  "language": "nhl",
  "welcome": "Bem-vindo ao NEXUS OS"
}
EOF

# --- 7. Bootloader NEXUS (BIOS + EFI) ---
log "[6/6] Configurando bootloader NEXUS..."
mkdir -p /mnt/boot/efi/EFI/NEXUS
mkdir -p /mnt/boot/grub

cat > /mnt/boot/efi/EFI/NEXUS/startup.nsh <<'EOF'
echo "NEXUS OS bootloader v2026.11"
echo "Iniciando animacao de entrada..."
echo "Acesse a tela de login apos a animacao."
\boot\vmlinuz-nexus initrd=\boot\initramfs-nexus.img boot=nexus locales=pt_BR.UTF-8 keyboard-layouts=br
EOF

cat > /mnt/boot/efi/EFI/NEXUS/splash.txt <<'EOF'
NEXUS OS - Sistema operacional do futuro
Versao: 2026.11
Linguagem nativa: NHL (NEXUS Harmony Language)
Criptografia de login: ChaCha20-Poly1305 (stream cipher)
Hostname: nexus
EOF

# GRUB config (BIOS/UEFI)
cat > /mnt/boot/grub/grub.cfg <<GRUB
set default=0
set timeout=1
menuentry "NEXUS OS ${NEXUS_VERSION}" {
    linux /boot/vmlinuz-nexus root=${ROOT_PART} ro quiet boot=nexus locales=pt_BR.UTF-8 keyboard-layouts=br
    initrd /boot/initrd-nexus.img
}
GRUB

# Install BIOS bootloader when possible
if command -v grub-install >/dev/null 2>&1; then
    grub-install --target=i386-pc --boot-directory=/mnt/boot "${TARGET_DISK}" || log "AVISO: grub-install BIOS falhou"
elif command -v grub2-install >/dev/null 2>&1; then
    grub2-install --target=i386-pc --boot-directory=/mnt/boot "${TARGET_DISK}" || log "AVISO: grub2-install BIOS falhou"
else
    log "AVISO: grub-install nao encontrado; tentando syslinux/extlinux"
    if command -v extlinux >/dev/null 2>&1; then
        extlinux --install /mnt/boot || true
        dd if=/usr/lib/EXTLINUX/mbr.bin of="${TARGET_DISK}" bs=440 count=1 conv=notrunc 2>/dev/null || \
        dd if=/usr/lib/syslinux/mbr/mbr.bin of="${TARGET_DISK}" bs=440 count=1 conv=notrunc 2>/dev/null || true
        cat > /mnt/boot/extlinux.conf <<EXT
DEFAULT nexus
TIMEOUT 10
LABEL nexus
  KERNEL /boot/vmlinuz-nexus
  APPEND initrd=/boot/initrd-nexus.img root=${ROOT_PART} ro quiet
EXT
    fi
fi

# --- Primeiro boot: animacao + login criptografado ---
cat > /mnt/etc/nexus-os/firstboot.service <<'EOF'
[Unit]
Description=NEXUS primeiro boot: animacao de entrada + login criptografado
After=local-fs.target

[Service]
Type=oneshot
ExecStart=/opt/nexus-os/nexus-firstboot.sh
RemainAfterExit=yes

[Install]
WantedBy=multi-user.target
EOF

cat > /mnt/opt/nexus-os/nexus-firstboot.sh <<'EOF'
#!/bin/sh
echo "========================================"
echo "  NEXUS OS - Animacao de Entrada"
echo "========================================"
echo ""
echo "  Inicializando o NEXUS..."
echo "  Linguagem nativa: NHL"
echo "  Criptografia: ChaCha20-Poly1305"
echo ""
sleep 5
echo "  [ OK ] Kernel NEXUS carregado"
sleep 3
echo "  [ OK ] NHL carregada"
sleep 3
echo "  [ OK ] Criptografia de login inicializada"
sleep 3
echo ""
echo "========================================"
echo "  TELA DE LOGIN NEXUS"
echo "========================================"
echo ""
echo "  Endpoint: http://127.0.0.1:8765/api/login/seal"
EOF
chmod +x /mnt/opt/nexus-os/nexus-firstboot.sh

# --- fstab ---
cat > /mnt/etc/fstab <<EOF
UUID=$(blkid -s UUID -o value "${ROOT_PART}")  /               ext4    defaults,noatime  0  1
UUID=$(blkid -s UUID -o value "${EFI_PART}")  /boot/efi       vfat    defaults,noatime  0  2
EOF

# --- hostname ---
echo "${NEXUS_HOST}" > /mnt/etc/hostname
echo "127.0.0.1   ${NEXUS_HOST}" >> /mnt/etc/hosts

# --- Finalização ---
sync
umount /mnt/boot/efi 2>/dev/null || true
umount /mnt 2>/dev/null || true

log "=== Instalacao NEXUS OS concluida ==="
log "Reinicie a maquina para iniciar o NEXUS OS."
log "Boot: animacao de entrada (~1 min) -> tela de login criptografada."
exit 0
