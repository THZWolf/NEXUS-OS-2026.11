# NEXUS OS — Instalador Bootstrap do Zero (Versão 1.0)

Este instalador cria o NEXUS OS do zero, independente de qualquer distribuição
Linux existente (sem depender de Ubuntu, WSL ou Debian). O kernel é renomeado
para **NEXUS** e a linguagem nativa do sistema é a **NHL (NEXUS Harmony
Language)**.

## Princípios
1. Virtual Machine first: a instalação parte do princípio de uma VM real
   (COMPUTER / PC) com disco vazio.
2. Sem dependência de distro host: todos os pacotes e o kernel são construídos
   ou baixados de fontes oficiais, sem chroot em Ubuntu/Debian.
3. Renomeação: LINUX → NEXUS em todos os pontos de identificação do sistema.
4. Linguagem nativa: NHL é a linguagem de comunicação máquina↔máquina do NEXUS.
5. Criptografia de login: ChaCha20-Poly1305 (stream cipher) no handshake de boot.

## Etapas da instalação
1. Particionar o disco alvo (GPT, partição EFI + raiz NEXUS).
2. Instalar o kernel NEXUS (renomeado) + initramfs.
3. Instalar o sistema base NEXUS (userspace mínimo).
4. Instalar a linguagem NHL + núcleo de criptografia de login.
5. Configurar o bootloader (animação de entrada → tela de login).
6. Finalizar: primeiro boot executa a animação de entrada (~1 min max),
   depois vai direto para a tela de login criptografada.
