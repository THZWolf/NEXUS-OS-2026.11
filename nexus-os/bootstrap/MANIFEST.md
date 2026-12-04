# Manifesto de Instalação NEXUS OS — Do Zero

## Versão: 2026.11
## Arquitetura: amd64
## Kernel: NEXUS (renomeado de LINUX)
## Linguagem nativa: NHL (NEXUS Harmony Language)
## Criptografia de login: ChaCha20-Poly1305 (stream cipher, troca acelerada)

## Princípio da instalação
A instalação parte de uma Virtual Machine com disco vazio (COMPUTER / PC real).
Não há dependência de Ubuntu, WSL ou Debian. O sistema é construído do zero
usando apenas os artefatos do NEXUS OS.

## Partições (GPT)
- NEXUS-EFI (fat32, 512 MiB, bootable)
- NEXUS-ROOT (ext4, resto do disco)

## Componentes instalados
1. Kernel NEXUS (vmlinuz-nexus + initramfs-nexus.img)
2. Userspace mínimo NEXUS (/opt/nexus-os/{core,language,ai,ui})
3. Linguagem NHL (/opt/nexus-os/language/)
4. Criptografia de login (/opt/nexus-os/core/login_crypto.py)
5. Serviço local NEXUS (porta 127.0.0.1:8765, loopback apenas)
6. Desktop futurista (/opt/nexus-os/index.html)

## Primeiro boot
- Animacao de entrada: ~1 min max (6 etapas, reduzida se exceder o tempo)
- Tela de login criptografada: handshake ChaCha20-Poly1305
- Servicos NEXUS iniciados apos o login

## Portas do servidor (diversificacao de fluxo)
- 8765: nexus-server (saude e eventos)
- 8766: avatar (comunicacao com o Nexus)
- 3001: Godseye (open-eye, quando habilitado)
- 8000: OpenJarvis (requer venv externo)
Cada porta tem capacidade de entrada e saida; ao atingir o limite de bites,
uma nova porta e criada a partir do ultimo numero da porta do gateway/proxy.

## ID e FLAGID
- 1 ID: diversifica os conjuntos de dados (tres numeros variaveis a NP)
- 1 FLAGID: TAG que limita a entrada de dados sem identificacao e
  biparticiona o caminho do fluxo de dados (bytes, megas ou superior)
- FLAGID determina o tamanho do volume do pacote; o ID vem acompanhado do
  termo e seu significado.
- Diversificacao de fluxo de entrada e saida em mais de 3 tunneis por porta.

## Linguagem NHL
- Símbolo mínimo: H (valor 6, número perfeito)
- Tokens: A–F (valores 1–6)
- Sem hierarquia de valores entre caracteres; apenas harmonia dos valores
  e equilíbrio/coesão dos argumentos da inteligência da máquina.
- Qualquer máquina NEXUS interpreta e lê a linguagem do código como uma
  conversa entre máquinas.
