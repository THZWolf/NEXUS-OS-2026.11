#!/usr/bin/env python3
"""Primeiro boot do NEXUS OS: animacao de entrada (~1 min max) -> tela de login criptografada."""
from __future__ import annotations

import asyncio
import time
from dataclasses import dataclass

from language.nexuslang import create_message, decode, encode, is_balanced
from core.login_crypto import LoginCrypto, LoginCryptoConfig
from core.local_protocol import seal_login_payload, open_login_payload, resolve_login_key


BOOT_ANIMATION_MAX_SECONDS = 60


@dataclass
class BootStep:
    name: str
    duration_seconds: float


BOOT_STEPS = [
    BootStep("Kernel NEXUS carregado", 3.0),
    BootStep("NHL carregada (sem hierarquia de caracteres)", 4.0),
    BootStep("Criptografia de login ChaCha20-Poly1305 inicializada", 4.0),
    BootStep("Portas de servidor verificadas (3+ tunneis)", 4.0),
    BootStep("Biparticao de fluxo de dados confirmada", 4.0),
    BootStep("ID e FLAGID determinados para diversificacao de conjuntos", 4.0),
]


def show_boot_banner() -> None:
    print("=" * 52)
    print("  NEXUS OS - Animacao de Entrada")
    print("=" * 52)
    print()
    print("  Sistema operativo do futuro")
    print("  Linguagem nativa: NHL")
    print("  Criptografia de login: ChaCha20-Poly1305 (stream cipher)")
    print()


def run_boot_animation() -> float:
    """Executa a animacao de entrada e retorna o tempo gasto (s)."""
    show_boot_banner()
    print("  Aguarde a animacao de entrada (max 60s)...")
    print()
    start = time.monotonic()
    for step in BOOT_STEPS:
        elapsed = time.monotonic() - start
        if elapsed >= BOOT_ANIMATION_MAX_SECONDS:
            print(f"  [!] Tempo maximo da animacao atingido ({elapsed:.0f}s)")
            break
        print(f"  [ OK ] {step.name}")
        time.sleep(min(step.duration_seconds, BOOT_ANIMATION_MAX_SECONDS - elapsed))
    total = time.monotonic() - start
    print()
    print(f"  Animacao concluida em {total:.1f}s")
    return total


def demo_login_handshake() -> None:
    """Demonstra o handshake de login criptografado (stream cipher)."""
    print("=" * 52)
    print("  TELA DE LOGIN NEXUS")
    print("=" * 52)
    print()
    print("  Iniciando handshake de login criptografado...")
    key = resolve_login_key()
    crypto = LoginCrypto(key, config=LoginCryptoConfig())
    print(f"  Backend: {crypto.backend}")
    print(f"  Tamanho da chave: {crypto.config.key_size} bytes")
    print()

    payload = b"nexus-login-session-001"
    sealed = crypto.encrypt(payload)
    opened = crypto.decrypt(sealed)
    assert opened == payload

    print("  [ OK ] Payload de login selado (ChaCha20-Poly1305)")
    print("  [ OK ] Payload de login aberto (integridade verificada)")
    print()
    print("  Acesso ao NEXUS liberado.")
    print()
    print("  Endpoint do servico: http://127.0.0.1:8765/health")
    print("  Endpoint de login:   http://127.0.0.1:8765/api/login/seal")
    print("  Endpoint NHL:        http://127.0.0.1:8765/api/nhl/converse")


def demo_nhl_conversation() -> None:
    """Demonstra conversa máquina↔máquina via NHL."""
    print("=" * 52)
    print("  CONVERSA MÁQUINA<->MÁQUINA (NHL)")
    print("=" * 52)
    print()
    streams = create_message("NEXUS", "LOGIN", "OK")
    for stream in streams:
        assert is_balanced(stream), "argumento nao harmonico"
        print(f"  Enviado:   {stream}")
        print(f"  Recebido:  {decode(stream)}")
    print()
    print("  Comunicacao máquina↔máquina estabelecida via NHL.")
    print()


def main() -> None:
    run_boot_animation()
    demo_login_handshake()
    demo_nhl_conversation()
    print("=" * 52)
    print("  NEXUS OS pronto para uso.")
    print("=" * 52)


if __name__ == "__main__":
    main()
