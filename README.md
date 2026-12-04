# NEXUS OS 2026.11

**Avatar 3D com IA local + God's Eye View (globo Cesium) — 100% offline.**

Este repositório reúne o módulo 3D do NEXUS OS 2026.11: um avatar holográfico que
conversa por texto com um modelo local e um globo 3D servido na própria máquina.
Nada sai do computador — sem nuvem, sem telemetria e sem chaves de API.

![Avatar NEXUS 3D](docs/img/avatar-3d.png)

## Destaques

- **Avatar 3D** em Three.js com núcleo de partículas, anéis e estados
  *em espera / ouvindo / pensando / falando*.
- **Chat offline** com [`qwen2.5:0.5b`](https://ollama.com) via Ollama, mais
  respostas locais instantâneas para identidade, status, segurança e globo.
- **God's Eye View**: build de produção em Cesium servido em
  `http://127.0.0.1:3001`, com a Terra renderizada e HUD tático.
- **Serviços systemd** com autostart: `nexus-avatar.service` e `open-eye.service`.
- **Instalador único** que copia apps, build, units, ícones, lançadores e atalhos,
  instala o histórico em `/var/lib/nexus-os` e integra os links ao dashboard.
- **Sem dependências Python externas**: apenas a biblioteca padrão (HTTP server,
  proxy Ollama, fila de eventos).

![God's Eye View 3D](docs/img/gods-eye-3d.png)

## Arquitetura

| Componente | Porta | Serviço | Código |
|---|---|---|---|
| Avatar NEXUS (núcleo 3D + chat) | `8766` | `nexus-avatar.service` | [`nexus-os/avatar/`](nexus-os/avatar) |
| God's Eye View (globo Cesium) | `3001` | `open-eye.service` | [`nexus-os/godseye/`](nexus-os/godseye) |
| Dashboard NEXUS OS | — | estático | [`nexus-os/index.html`](nexus-os/index.html) |

O avatar responde instantaneamente a intenções comuns e usa o Ollama apenas para
perguntas abertas. O globo é o build de produção do God's Eye (`dist/`) servido
por um HTTP server mínimo, com SPA fallback, MIME e cache — sem Node em execução.

## Requisitos

- Linux (testado em Debian 13 / NEXUS OS 2026.11, XFCE e Firefox ESR)
- Python 3.9+
- [Ollama](https://ollama.com) ativo em `127.0.0.1:11434` com `qwen2.5:0.5b`
- Build do God's Eye em `/home/Salles/gods-eye-view/dist` (ou ajuste no instalador)
- 2 GB de RAM são suficientes para **um** app 3D por vez

## Instalação

```sh
git clone https://github.com/THZWolf/NEXUS-OS-2026.11.git
cd NEXUS-OS-2026.11
sudo bash nexus-os/install-avatar-godseye.sh
```

O instalador:

1. copia o avatar para `/opt/nexus-os/avatar/`;
2. copia o build do globo para `/var/lib/nexus-os/godseye/dist/`;
3. instala e habilita as duas units systemd;
4. cria ícones, lançadores e atalhos na área de trabalho;
5. adiciona os links de Avatar e God's Eye ao dashboard;
6. acrescenta a seção de uso ao guia do usuário.

## Uso

- Área de trabalho → **Avatar NEXUS** ou **God's Eye View 3D**.
- Ou abra <http://127.0.0.1:8766> e <http://127.0.0.1:3001>.
- `http://127.0.0.1:8766/api/status` mostra RAM, uptime, Ollama e globo.
- Histórico do avatar: `/var/lib/nexus-os/avatar/events.jsonl` (local).

## Validação nesta VM

- Chat local (identidade/status): **0 ms**, sem tocar no modelo.
- Modelo `qwen2.5:0.5b` (CPU, 2 GB): **8 s** com modelo carregado e **28 s** a frio.
- Globo Cesium renderizando a Terra no Firefox ESR (WebGL por software).
- Reboot completo da VM: os dois serviços subiram sozinhos (`enabled`/`active`).

## Estrutura

```
nexus-os/
  avatar/            app 3D (HTML/CSS/JS + Three.js) e servidor do chat
  godseye/           servidor estático do build Cesium
  systemd/           nexus-avatar.service, open-eye.service
  launchers/         ícones, lançadores e atalhos .desktop
  core/              protocolo local, criptografia de login, runtime híbrido
  language/          NHL (NEXUS Harmony Language)
  ai/                personalidade do avatar
  ui/                assistente de instalação
  bootstrap/         instalador do sistema
  install-avatar-godseye.sh
  patch-dashboard-3d.py
docs/
  img/               capturas de tela
  VM-NEXUS.md        configuração da VM de validação
```

## Limitações

- A VM de referência tem 2 GB de RAM e WebGL por software: use **um app 3D por
  vez** e espere a primeira resposta do modelo (20–60 s a frio).
- O God's Eye depende de tiles/feeds externos quando online; a interface e o
  globo base funcionam localmente.
- Este repositório contém o módulo 3D e o código do NEXUS OS presente nesta
  árvore; a imagem ISO e os artefatos de build ficam no repositório principal
  da organização.

## Créditos e licenças

- [Three.js](https://threejs.org) — MIT (vendorizado em `nexus-os/avatar/three.module.js`).
- [CesiumJS](https://cesium.com/platform/cesiumjs/) e o projeto God's Eye View —
  consulte os respectivos repositórios e licenças.
- [Ollama](https://ollama.com) e `qwen2.5:0.5b` — consulte as licenças dos projetos.
- NEXUS OS 2026.11 — código deste repositório.
