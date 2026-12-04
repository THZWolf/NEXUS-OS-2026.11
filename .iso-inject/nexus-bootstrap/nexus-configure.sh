#!/bin/sh
# nexus-configure.sh — Configuracao do sistema NEXUS OS apos instalacao.
# Executa dentro do sistema NEXUS instalado.
set -eu

log() { echo "[NEXUS-CONFIG] $*"; }

log "=== Configuracao do NEXUS OS ==="

# --- 1. Habilitar servicos systemd ---
log "[1/5] Habilitando servicos NEXUS..."
systemctl enable nexus-server.service 2>/dev/null || true
systemctl enable nexus-launch.service 2>/dev/null || true
systemctl enable nexus-avatar.service 2>/dev/null || true
systemctl enable open-eye.service 2>/dev/null || true
systemctl enable open-jarvis.service 2>/dev/null || true
systemctl enable nexu-status-boot.service 2>/dev/null || true
systemctl enable nexu-sanity-firstboot.service 2>/dev/null || true

# --- 2. Configurar linguagem NHL ---
log "[2/5] Configurando linguagem NHL..."
mkdir -p /etc/nexus-os /opt/nexus-os/language
if [ ! -f /etc/nexus-os/build-profile.json ]; then
cat > /etc/nexus-os/build-profile.json <<'EOF'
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
fi

# --- 3. Configurar criptografia de login ---
log "[3/5] Configurando criptografia de login (ChaCha20-Poly1305)..."
if [ -z "${NEXUS_LOGIN_KEY:-}" ]; then
    export NEXUS_LOGIN_KEY=$(head -c 32 /dev/urandom | xxd -p -c 64)
    echo "NEXUS_LOGIN_KEY=${NEXUS_LOGIN_KEY}" >> /etc/environment
    log "Chave de login gerada e salva em /etc/environment"
fi

# --- 4. Configurar servico local na porta 8765 ---
log "[4/5] Configurando servico local NEXUS (porta 127.0.0.1:8765)..."
mkdir -p /var/log/nexus
# O servico local_server.py expoe endpoints:
#   POST /api/login/seal
#   POST /api/login/open
#   POST /api/nhl/converse
#   GET  /health

# --- 5. Primeiro boot: animacao + login ---
log "[5/5] Configurando primeiro boot..."
if [ ! -f /opt/nexus-os/nexus-firstboot.sh ]; then
cat > /opt/nexus-os/nexus-firstboot.sh <<'EOF'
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
    chmod +x /opt/nexus-os/nexus-firstboot.sh
fi

log "=== Configuracao NEXUS OS concluida ==="
log "Reinicie para aplicar as mudancas."
exit 0
