#!/bin/bash
# NEXUS Desktop Styles Setup
# Aplica múltiplos estilos/ temáticas para o ambiente XFCE após instalação
# Este script deve ser executado como root após o primeiro boot

set -e

echo "=== NEXUS Desktop Styles Setup ==="
echo ""

# Cores e variáveis
THEME_DIR="/usr/share/themes"
XDG_CONFIG="$HOME/.config/xfce4"

# Criar diretórios se não existirem
mkdir -p "$THEME_DIR"
mkdir -p "$XDG_CONFIG/xfce4/panel"
mkdir -p "$XDG_CONFIG/xfce4/wm"

# ==========================================
# Tema 1: NEXUS Aurora (com gradient aurora)
# ==========================================
setup_theme_aurora() {
    echo "[Tema 1] Configurando NEXUS Aurora..."
    
    # Baixar/criar tema aurora (simulado - usar tema existente ou criar)
    # Em ambiente real, isso copiaria um tema pré-packaged
    
    # Criar diretório do tema
    mkdir -p "$THEME_DIR/NEXUS-Aurora"
    
    # Configurações do tema (arquivo gtk-3.0.css cat)
    cat > "$THEME_DIR/NEXUS-Aurora/gtk-3.0.css" << 'EOF'
/* NEXUS Aurora Theme - Gradiente aurora */
@define-color #79bff9;  /* azul nexus */
@define-color #c0d9ff;  /* azul claro */
@define-color #6b9dc2;  /* azul médio */
@define-color #4a7cbe;  /* azul escuro */

.window.titlebar {
    background: linear-gradient(90deg, @define-color #79bff9, @define-color #6b9dc2);
    color: white;
}

.button {
    border: 1px solid @define-color #6b9dc2;
    border-radius: 4px;
    min-width: 60px;
    padding: 5px 10px;
}

.button:hover {
    background: @define-color #6b9dc2;
    color: white;
}

.entry {
    border: 1px solid @define-color #6b9dc2;
    border-radius: 4px;
    padding: 5px;
}

/* Scrollbar */
.scrollbar {
    width: 8px;
    background: rgba(107, 157, 194, 0.3);
    margin: 2px;
}

.scrollbar slider {
    background: @define-color #6b9dc2;
    min-height: 20px;
}
EOF

    # Configurar tema GTK
    echo "GTK_THEME='NEXUS-Aurora'" >> "$HOME/.config/xfce4/xfconf-xml.hroute" 2>/dev/null || \
    xfconf-query -c xsettings -p /Net/ThemeName -s "NEXUS-Aurora" 2>/dev/null || \
    echo "export GTK_THEME='NEXUS-Aurora'" >> "$HOME/.xprofile"

    echo "  → Tema Aurora aplicado"
}

# ==========================================
# Tema 2: NEXUS Night (modo escuro)
# ==========================================
setup_theme_night() {
    echo "[Tema 2] Configurando NEXUS Night (modo escuro)..."
    
    mkdir -p "$THEME_DIR/NEXUS-Night"
    
    cat > "$THEME_DIR/NEXUS-Night/gtk-3.0.css" << 'EOF'
/* NEXUS Night Theme - Escuro */
@define-color #1e2326;  /* fundo dark */
@define-color #282c34;  /* mais escuro */
@define-color #525d77;  /* texto */
@define-color #a9b1b7;  /* texto claro */

.window.titlebar {
    background: linear-gradient(90deg, @define-color #1e2326, @define-color #282c34);
    color: @define-color #a9b1b7;
}

.button {
    border: 1px solid @define-color #525d77;
    border-radius: 4px;
    min-width: 60px;
    padding: 5px 10px;
    background: @define-color #282c34;
    color: @define-color #a9b1b7;
}

.button:hover {
    background: @define-color #3e4a62;
}

.entry {
    border: 1px solid @define-color #525d77;
    border-radius: 4px;
    padding: 5px;
    background: @define-color #20252a;
    color: @define-color #a9b1b7;
}

/* Scrollbar */
.scrollbar {
    width: 8px;
    background: rgba(40, 44, 52, 0.5);
    margin: 2px;
}

.scrollbar slider {
    background: @define-color #525d77;
    min-height: 20px;
}
EOF

    echo "xfconf-query -c xsettings -p /Net/ThemeName -s 'NEXUS-Night'" | bash 2>/dev/null || \
    echo "export GTK_THEME='NEXUS-Night'" >> "$HOME/.xprofile"

    echo "  → Tema Night aplicado"
}

# ==========================================
# Tema 3: NEXUS Cyber (estilo cyberpunk)
# ==========================================
setup_theme_cyber() {
    echo "[Tema 3] Configurando NEXUS Cyber..."
    
    mkdir -p "$THEME_DIR/NEXUS-Cyber"
    
    cat > "$THEME_DIR/NEXUS-Cyber/gtk-3.0.css" << 'EOF'
/* NEXUS Cyber Theme - Cyberpunk */
@define-color #ff00ff;  /* magenta */
@define-color #00ffff;  /* ciano */
@define-color #ff8c00;  /* laranja */
@define-color #00f5d4;  /* verde turquesa */

.window.titlebar {
    background: linear-gradient(90deg, @define-color #ff00ff, @define-color #00ffff);
    color: black;
    text-shadow: 0 0 5px @define-color #ff00ff;
}

.button {
    border: 2px solid @define-color #ff00ff;
    border-radius: 6px;
    min-width: 60px;
    padding: 5px 10px;
    background: transparent;
    color: @define-color #ff00ff;
}

.button:hover {
    background: @define-color #ff00ff;
    color: black;
}

.entry {
    border: 2px solid @define-color #00ffff;
    border-radius: 6px;
    padding: 5px;
    background: rgba(0, 0, 0, 0.5);
    color: @define-color #00ffff;
}

.separator {
    background: @define-color #ff00ff;
    height: 2px;
}

/* Indicators */
notebook tab {
    color: @define-color #ff00ff;
}
EOF

    echo "xfconf-query -c xsettings -p /Net/ThemeName -s 'NEXUS-Cyber'" | bash 2>/dev/null || \
    echo "export GTK_THEME='NEXUS-Cyber'" >> "$HOME/.xprofile"

    echo "  → Tema Cyber aplicado"
}

# ==========================================
# Configurar autologin XFCE
# ==========================================
setup_autologin() {
    echo "[Config] Configurando autologin XFCE..."
    
    # Habilitar auto-login via lightdm
    mkdir -p /etc/lightdm
    cat > /etc/lightdm/lightdm.conf << 'EOF'
[SeatDefaults]
autologin-user=$SUDO_USER
autologin-user-timeout=0
autologin-session=xfce
EOF

    # Alternativamente, configurar via xfconf
    xfconf-query -c xfce4-session -p /saving/auto --create --type bool --set true 2>/dev/null || true
    
    echo "  → Autologin configurado"
}

# ==========================================
# Aplicar fundo de tela NEXUS
# ==========================================
setup_wallpaper() {
    echo "[Wall] Configurando fundo de tela NEXUS..."
    
    # Criar diretório de fundos
    mkdir -p "$HOME/Pictures/Wallpapers"
    
    # Definir fundo via xfconf (usando cor sólida como base)
    xfconf-query -c xfce4-desktop -p /backdrop/screen0/DEFAULT -s "" 2>/dev/null || \
    echo "/usr/share/backgrounds/archlinux/arch-logo.png" | xfconf-query -c xfce4-desktop -p /backdrop/screen0/DEFAULT -s - 2>/dev/null || true
    
    # Criar fundo gradient simples como alternativa
    cat > /tmp/nexus-wallpaper.png << 'ENDIMG'
# Este seria um PNG com o design NEXUS
# Para agora, configuramos cor de fundo
xfconf-query -c xfce4-desktop -p /general/back_color -s "#0d1117" 2>/dev/null || true
echo "  → Fundo configurado (cor #0d1117)"
}

# ==========================================
# Instalar extensões NEXUS
# ==========================================
setup_extensions() {
    echo "[Ext] Instalando extensões NEXUS..."
    
    # Criar diretório para extensões
    mkdir -p "$HOME/.config/xfce4/panel/plugins"
    
    # Nota: XFCE não tem extensões como GNOME,
    # mas podemos configurar panel plugins
    echo "  → Estrutura de extensões preparada"
    
    # Criar plugin de relógio NEXUS
    mkdir -p "$HOME/.config/xfce4/panel/plugins/clock-nexus"
    cat > "$HOME/.config/xfce4/panel/plugins/clock-nexus/description.json" << 'EOF'
{
  "name": "NEXUS Clock",
  "id": "clock-nexus",
  "type": "clock",
  "config": {
    "format": "%H:%M:%S",
    "timezone": "America/Sao_Paulo"
  }
}
EOF
    
    echo "  → Plugin de clock NEXUS criado"
}

# ==========================================
# Função principal
# ==========================================
main() {
    echo "=========================================="
    echo "  NEXOS Desktop Styles Setup"
    echo "  Aplicando múltiplos estilos para XFCE"
    echo "=========================================="
    echo ""
    
    # Verificar se estamos como root
    if [ "$(id -u)" -ne 0 ]; then
        echo "Erro: Execute como root (sudo ./nexus-desktop-styles.sh)"
        exit 1
    fi
    
    setup_autologin
    setup_theme_aurora
    setup_theme_night
    setup_theme_cyber
    setup_wallpaper
    setup_extensions
    
    echo ""
    echo "=========================================="
    echo "  ✅ Setup Concluído!"
    echo "  Todas as estilos foram aplicados."
    echo "  Reiniciando XFCE para efeitos..."
    echo "=========================================="
    
    # Reiniciar XFCE session
    pkill -x xfce4-session 2>/dev/null || true
    sleep 2
    startxfce4 2>/dev/null || true
}

# Executar main
main "$@"