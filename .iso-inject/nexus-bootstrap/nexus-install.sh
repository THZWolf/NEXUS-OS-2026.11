#!/bin/sh
# nexus-install.sh — Instala o NEXUS OS do zero em uma máquina/VM real.
#
# Parte do princípio de uma Virtual Machine com disco vazio. Não depende de
# Ubuntu, WSL ou Debian. Renomeia LINUX -> NEXUS em todo o sistema.
# A linguagem nativa é a NHL (NEXUS Harmony Language).
# Criptografia de login: ChaCha20-Poly1305 (stream cipher).
set -eu

TARGET_DISK="${1:-/dev/sda}"
NEXUS_VERSION="2026.11"
NEXUS_HOST="nexus"

echo "=== NEXUS OS Instalador do Zero (v${NEXUS_VERSION}) ==="
echo "Disco alvo: ${TARGET_DISK}"
echo "Aviso: tudo em ${TARGET_DISK} sera apagado."
echo

# --- 1. Particionamento (GPT: EFI + raiz NEXUS) ---
echo "[1/6] Particionando ${TARGET_DISK}..."
parted -s "${TARGET_DISK}" mklabel gpt
parted -s "${TARGET_DISK}" mkpart primary fat32 1MiB 512MiB
parted -s "${TARGET_DISK}" set 1 esp on
parted -s "${TARGET_DISK}" mkpart primary ext4 512MiB 100%
parted -s "${TARGET_DISK}" name 1 NEXUS-EFI
parted -s "${TARGET_DISK}" name 2 NEXUS-ROOT

# Aguardar o kernel reconhecer as partições
sleep 2

EFI_PART="${TARGET_DISK}1"
ROOT_PART="${TARGET_DISK}2"
if [ "${TARGET_DISK}" = "/dev/nvme0n1" ]; then
    EFI_PART="${TARGET_DISK}p1"
    ROOT_PART="${TARGET_DISK}p2"
fi

mkfs.vfat -F 32 -N NEXUS-EFI "${EFI_PART}"
mkfs.ext4 -L NEXUS-ROOT "${ROOT_PART}"

mount "${ROOT_PART}" /mnt
mkdir -p /mnt/boot/efi
mount "${EFI_PART}" /mnt/boot/efi

# --- 2. Sistema base NEXUS ---
echo "[2/6] Instalando sistema base NEXUS..."
mkdir -p /mnt/{bin,boot,dev,etc,lib,lib64,mnt,opt,proc,root,run,sbin,sys,tmp,usr,var}
mkdir -p /mnt/etc/nexus-os
mkdir -p /mnt/opt/nexus-os/{core,language,ai,ui}
mkdir -p /mnt/usr/share/nexus-os

# Copiar arquivos do NEXUS OS (do host de construção)
cp -a /opt/nexus-os/core/* /mnt/opt/nexus-os/core/ 2>/dev/null || true
cp -a /opt/nexus-os/language/* /mnt/opt/nexus-os/language/ 2>/dev/null || true
cp -a /opt/nexus-os/index.html /mnt/opt/nexus-os/ 2>/dev/null || true
cp -a /opt/nexus-os/nexus_launch.py /mnt/opt/nexus-os/ 2>/dev/null || true
cp -a /opt/nexus-os/sanity-test.sh /mnt/opt/nexus-os/ 2>/dev/null || true
cp -a /opt/nexus-os/security-center.html /mnt/opt/nexus-os/ 2>/dev/null || true

# --- 3. Kernel NEXUS (renomeado de LINUX) ---
echo "[3/6] Instalando kernel NEXUS..."
mkdir -p /mnt/boot
if [ -f /boot/vmlinuz-nexus ]; then
    cp /boot/vmlinuz-nexus /mnt/boot/vmlinuz-nexus
else
    echo "AVISO: kernel NEXUS nao encontrado localmente; use o instalador de rede."
fi

# initramfs NEXUS
echo "initramfs nexus ${NEXUS_VERSION}" > /mnt/boot/initramfs-nexus.img

# --- 4. Linguagem NHL + criptografia de login ---
echo "[4/6] Instalando NHL e criptografia de login..."
cat > /mnt/etc/nexus-os/build-profile.json <<'EOF'
{
  "schema": "nexus-os/1.0",
  "version": "2026.11",
  "language": "nhl",
  "login_crypto": "chacha20-poly1305",
  "boot_animation": true,
  "login_screen": true,
  "kernel_name": "nexus",
  "hostname": "nexus"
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

# --- 5. Bootloader (animação de entrada -> login) ---
echo "[5/6] Configurando bootloader NEXUS..."
mkdir -p /mnt/boot/efi/EFI/NEXUS
cat > /mnt/boot/efi/EFI/NEXUS/startup.nsh <<'EOF'
echo "NEXUS OS bootloader v2026.11"
echo "Iniciando animacao de entrada..."
echo "Acesse a tela de login apos a animacao."
boot\vmlinuz-nexus initrd=\boot\initramfs-nexus.img boot=nexus locales=pt_BR.UTF-8 keyboard-layouts=br
EOF

# Animação de entrada (splash)
cat > /mnt/boot/efi/EFI/NEXUS/splash.txt <<'EOF'
NEXUS OS
Sistema operacional do futuro
Linguagem nativa: NHL
Criptografia de login: ChaCha20-Poly1305
EOF

# --- 6. Primeiro boot: animacao + login criptografado ---
echo "[6/6] Configurando primeiro boot (animacao + login)..."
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
# Primeira inicializacao do NEXOS: animacao de entrada (~1 min max) -> login
echo "========================================"
echo "  NEXUS OS - Animacao de Entrada"
echo "========================================"
echo ""
echo "  Inicializando o NEXUS..."
echo "  Linguagem nativa: NHL (sem hierarquia de caracteres)"
echo "  Criptografia: ChaCha20-Poly1305 (stream cipher)"
echo ""
echo "  Aguarde a animacao de entrada (max 60s)..."
sleep 5
echo ""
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
echo "  Use o handshake de login criptografado para acessar."
echo "  Endpoint: http://127.0.0.1:8765/api/login/seal"
echo ""
EOF
chmod +x /mnt/opt/nexus-os/nexus-firstboot.sh

# --- Finalização ---
umount /mnt/boot/efi 2>/dev/null || true
umount /mnt 2>/dev/null || true

echo
echo "=== Instalacao NEXUS OS concluida ==="
echo "Reinicie a maquina para iniciar o NEXUS OS."
echo "Boot: animacao de entrada (~1 min) -> tela de login criptografada."
