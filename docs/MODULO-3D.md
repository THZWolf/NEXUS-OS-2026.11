# NEXUS OS 2026.11

**Avatar 3D com IA local + God's Eye View (globo Cesium) — 100% offline.**

Este documento descreve o módulo 3D do NEXUS OS 2026.11: um avatar holográfico que
conversa por texto com um modelo local e um globo 3D servido na própria máquina.
Nada sai do computador — sem nuvem, sem telemetria e sem chaves de API.

![Avatar NEXUS 3D](img/avatar-3d.png)

## Destaques

- **Avatar 3D** em Three.js com núcleo de partículas, anéis e estados
  *em espera / ouvindo / pensando / falando*.
- **Chat offline** com [`qwen2.5:0.5b`](https://ollama.com) via Ollama, mais
  respostas locais instantâneas para identidade, status, projeto, instalação,
  data/hora, disco, CPU, segurança, globo e diagnóstico.
- **Diagnóstico assistido**: `nexus-doctor` verifica serviços, portas, RAM,
  disco, modelo e arquivos 3D; o mesmo relatório aparece em
  `GET /api/diagnostics` e no dashboard.
- **Dashboard ao vivo** em `http://127.0.0.1:8766/dashboard`, com RAM, disco,
  uptime, modelo, serviços e verificações reais em vez de dados demonstrativos.
- **God's Eye View**: build de produção em Cesium servido em
  `http://127.0.0.1:3001`, com a Terra renderizada e HUD tático.
- **Serviços systemd** com autostart: `nexus-avatar.service` e `open-eye.service`.
- **Instalador único** que copia apps, build, units, ícones, lançadores e atalhos,
  instala o histórico em `/var/lib/nexus-os`, o `nexus-doctor` e integra os links
  ao dashboard.
- **Sem dependências Python externas**: apenas a biblioteca padrão (HTTP server,
  proxy Ollama, diagnóstico, fila de eventos).

![God's Eye View 3D](img/gods-eye-3d.png)

## Arquitetura

| Componente | Porta | Serviço | Código |
|---|---|---|---|
| Avatar NEXUS (núcleo 3D + chat) | `8766` | `nexus-avatar.service` | [`nexus-os/avatar/`](../nexus-os/avatar) |
| God's Eye View (globo Cesium) | `3001` | `open-eye.service` | [`nexus-os/godseye/`](../nexus-os/godseye) |
| Dashboard NEXUS | `8766/dashboard` | `nexus-avatar.service` | [`nexus-os/index.html`](../nexus-os/index.html) |

O avatar responde instantaneamente a intenções comuns e usa o Ollama apenas para
perguntas abertas. O globo é o build de produção do God's Eye (`dist/`) servido
por um HTTP server mínimo, com SPA fallback, MIME e cache — sem Node em execução.

## Endpoints

| Método | Rota | Uso |
|---|---|---|
| GET | `/health` | saúde do serviço |
| GET | `/api/status` | RAM, CPU, disco, uptime, Ollama e globo |
| GET | `/api/personality` | nome, tema e modelo |
| GET | `/api/history` | últimas mensagens locais |
| GET | `/api/diagnostics` | relatório do `nexus-doctor` |
| GET | `/dashboard` | dashboard com estado ao vivo |
| POST | `/api/chat` | conversa (local ou modelo) |
| POST | `/api/warm` | pré-carrega o modelo |
| POST | `/api/clear` | apaga o histórico local |

O servidor escuta apenas em `127.0.0.1`, valida `Host`/`Origin` de loopback e
fecha a conexão em erros para não contaminar keep-alive.

## Requisitos

- Linux (testado em Debian 12 / NEXUS OS 2026.11, XFCE e Firefox ESR)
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
5. adiciona Avatar, Dashboard ao vivo e God's Eye ao dashboard;
6. instala o `nexus-doctor` e acrescenta a seção de uso ao guia do usuário.

## Uso

- Área de trabalho → **Avatar NEXUS**, **NEXUS OS** (dashboard) ou
  **God's Eye View 3D**.
- Ou abra <http://127.0.0.1:8766>, <http://127.0.0.1:8766/dashboard> e
  <http://127.0.0.1:3001>.
- `http://127.0.0.1:8766/api/status` mostra RAM, CPU, disco, uptime, Ollama e globo.
- Histórico do avatar: `/var/lib/nexus-os/avatar/events.jsonl` (local).

## Diagnóstico

```sh
nexus-doctor            # relatório legível
nexus-doctor --json     # relatório para scripts
sudo nexus-doctor --fix # reinicia serviços com falha
```

O comando verifica RAM, disco, Ollama, modelo, Avatar, God's Eye, arquivos 3D,
dashboard e permissão do histórico. O mesmo relatório aparece em
`GET /api/diagnostics` e no dashboard.

## Testes

```sh
cd nexus-os/avatar
python3 -m unittest discover -s tests
```

Os 68 testes cobrem respostas locais, conhecimento do projeto, personalidade,
histórico, diagnóstico, CLI do doctor, arquivos estáticos, rotas HTTP, dashboard
e o servidor do globo, sem Ollama, rede externa ou navegador.

## Validação nesta VM

- Chat local (identidade/status/projeto/data/hora/disco): **0 ms**, sem tocar no modelo.
- Modelo `qwen2.5:0.5b` (CPU, 2 GB): **~2,5 a 5 s** com modelo carregado; a primeira
  resposta a frio pode levar de 20 a 60 s.
- Pré-aquecimento no boot: o modelo fica pronto em ~20 a 60 s após o serviço subir.
- Avatar: WebGL2 ativo, globo online, zero erros de console/rede.
- God's Eye: Terra renderizada no Firefox ESR, zero erros de console/rede.
- `nexus-doctor`: 9 verificações, todas OK após o boot.
- Reboot completo da VM: os dois serviços subiram sozinhos (`enabled`/`active`).

## Estrutura

```text
nexus-os/
  avatar/            app 3D (HTML/CSS/JS + Three.js) e backend do chat
    nexus_avatar/    config, personalidade, status, conhecimento, respostas,
                     diagnóstico, doctor, histórico, Ollama e HTTP
    js/              módulos ES da cena, do chat, do status e do dashboard
    tests/           testes com unittest (sem dependências)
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
  MODULO-3D.md       este documento
```

## Limitações

- A VM de referência tem 2 GB de RAM e WebGL por software: use **um app 3D por
  vez** e espere a primeira resposta do modelo (20–60 s a frio).
- O modelo `qwen2.5:0.5b` é pequeno: para perguntas abertas, a qualidade é
  limitada. As respostas sobre o NEXUS são determinísticas e verificáveis.
- O God's Eye depende de tiles/feeds externos quando online; a interface e o
  globo base funcionam localmente.
- Este repositório reúne o código-fonte completo do NEXUS OS 2026.11 disponível
  nesta árvore; imagens ISO, instaladores binários e artefatos de build pesados
  ficam fora do Git e são gerados pelos scripts em `iso/` e `nexu-builder/`.

## Créditos e licenças

- [Three.js](https://threejs.org) — MIT (vendorizado em `nexus-os/avatar/three.module.js`).
- [CesiumJS](https://cesium.com/platform/cesiumjs/) e o projeto God's Eye View —
  consulte os respectivos repositórios e licenças.
- [Ollama](https://ollama.com) e `qwen2.5:0.5b` — consulte as licenças dos projetos.
- NEXUS OS 2026.11 — código deste repositório.
