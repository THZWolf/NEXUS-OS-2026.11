# Avatar 3D e God's Eye View no NEXUS OS

Dois aplicativos 3D locais que rodam 100% offline na VM NEXUS OS 2026.11,
sem dependências além do Python 3 padrão, do Ollama e de um navegador.

## Componentes

| Componente | Porta | Serviço | Código |
|---|---|---|---|
| Avatar NEXUS (núcleo 3D + chat) | 8766 | `nexus-avatar.service` | `avatar/` |
| God's Eye View (globo Cesium) | 3001 | `open-eye.service` | `godseye/` |
| Dashboard ao vivo | 8766/dashboard | `nexus-avatar.service` | `index.html` + `avatar/js/dashboard.js` |

O avatar responde instantaneamente a intenções comuns (identidade, status,
projeto, instalação, data/hora, disco, CPU, segurança, globo e diagnóstico) e
usa o modelo `qwen2.5:0.5b` via Ollama para perguntas abertas. O globo serve o
build de produção do God's Eye (Cesium) na raiz da porta 3001, sem `vite` e sem
Node em tempo de execução.

## Estrutura do código

```text
avatar/
  server.py              ponto de entrada (compatível com o systemd)
  nexus_avatar/          backend em biblioteca padrão
    config.py            portas, caminhos e limites
    personality.py       perfil, tema e prompt de sistema
    status.py            RAM, CPU, disco, uptime, Ollama e globo
    knowledge.py         fatos do projeto usados nas respostas locais
    quick_replies.py     respostas locais instantâneas
    diagnostics.py       verificações de serviços, portas, RAM e disco
    doctor.py            CLI nexus-doctor
    history.py           events.jsonl e rotação
    ollama.py            /api/chat, trava de concorrência e pré-aquecimento
    web.py               rotas HTTP e arquivos estáticos
  app.js                 entrada do front-end
  js/                    módulos ES (cena, chat, status, estado e dashboard)
  tests/                 testes com unittest (sem dependências)
godseye/
  server.py              servidor estático do build Cesium
```

## Endpoints do avatar

| Método | Rota | Uso |
|---|---|---|
| GET | `/health` | saúde do serviço |
| GET | `/api/status` | RAM, CPU, disco, uptime, Ollama e globo |
| GET | `/api/personality` | nome, tema e modelo |
| GET | `/api/history` | últimas mensagens locais |
| GET | `/api/diagnostics` | relatório completo do `nexus-doctor` |
| GET | `/dashboard` | dashboard com estado ao vivo |
| POST | `/api/chat` | conversa (local ou modelo) |
| POST | `/api/warm` | pré-carrega o modelo |
| POST | `/api/clear` | apaga o histórico local |

O servidor escuta apenas em `127.0.0.1`, valida `Host`/`Origin` de loopback e
fecha a conexão em respostas de erro para não contaminar keep-alive.

## Instalação (na VM)

Pré-requisitos: Ollama ativo com `qwen2.5:0.5b`, build do God's Eye em
`/home/Salles/gods-eye-view/dist` e Firefox ESR.

```sh
sudo bash nexus-os/install-avatar-godseye.sh
```

O instalador:

1. copia o app para `/opt/nexus-os/avatar/`;
2. copia o build do globo para `/var/lib/nexus-os/godseye/dist/`;
3. instala e habilita `nexus-avatar.service` e `open-eye.service`;
4. cria ícones, lançadores e atalhos na área de trabalho;
5. integra o Avatar, o Dashboard ao vivo e o God's Eye ao dashboard;
6. instala o `nexus-doctor` e acrescenta a seção de uso ao guia do usuário.

## Uso

- Área de trabalho → **Avatar NEXUS**, **NEXUS OS** (dashboard) ou
  **God's Eye View 3D**.
- Direto no navegador: <http://127.0.0.1:8766>,
  <http://127.0.0.1:8766/dashboard> e <http://127.0.0.1:3001>.
- Em 2 GB de RAM, use **um app 3D por vez** para manter a fluidez.

## Diagnóstico

```sh
nexus-doctor            # relatório legível
nexus-doctor --json     # relatório para scripts
sudo nexus-doctor --fix # reinicia serviços com falha
```

O comando verifica RAM, disco, Ollama, modelo, Avatar, God's Eye, arquivos 3D,
dashboard e permissão do histórico. O mesmo relatório aparece em
`GET /api/diagnostics` e no dashboard.

Diagnóstico manual:

```sh
systemctl status nexus-avatar open-eye
journalctl -u nexus-avatar -n 40 --no-pager
journalctl -u open-eye -n 40 --no-pager
curl -s http://127.0.0.1:8766/api/status
```

## Testes

```sh
cd nexus-os/avatar
python3 -m unittest discover -s tests
```

Os testes cobrem respostas locais, conhecimento do projeto, personalidade,
histórico/rotação, diagnóstico, CLI do doctor, resolução segura de arquivos
estáticos, rotas HTTP, dashboard e o servidor do globo. Não precisam de Ollama,
rede externa nem navegador.

Histórico do avatar: `/var/lib/nexus-os/avatar/events.jsonl` (local, sem telemetria).
