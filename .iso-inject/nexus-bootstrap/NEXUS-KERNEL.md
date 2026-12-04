# NEXUS Kernel — manifesto (renomeado de LINUX)

Este documento registra a renomeação do kernel LINUX para **NEXUS** em todo o
sistema operacional NEXUS OS. A partir desta versão, o sistema não se identifica
mais como Linux; identifica-se como NEXUS.

## Identificação do sistema
- Nome do sistema: NEXUS OS
- Nome do kernel: NEXUS
- Versão: 2026.11
- Arquitetura: amd64
- Hostname padrão: nexus

## Pontos de renomeação
- /etc/hostname: nexus
- /etc/os-release: NAME="NEXUS OS"
- /boot/vmlinuz: /boot/vmlinuz-nexus
- /boot/initramfs: /boot/initramfs-nexus.img
- Bootloader: NEXUS (EFI/NEXUS/startup.nsh)
- Serviços systemd: nexus-*.service
- Linguagem nativa: NHL

## Princípio de execução
O kernel NEXUS roda diretamente no hardware/VM (COMPUTER / PC real), sem
depender de qualquer distribuição Linux como host. A instalação e execução
são independentes de Ubuntu, WSL ou Debian.

## Comunicação máquina↔máquina
O NEXUS usa a NHL (NEXUS Harmony Language) como linguagem de comunicação
entre máquinas, sem hierarquia de valores entre caracteres.
