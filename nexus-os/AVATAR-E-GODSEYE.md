# Avatar 3D e God's Eye View no NEXUS OS

Dois aplicativos 3D locais que rodam 100% offline na VM NEXUS OS 2026.11,
sem dependências além do Python 3 padrão, do Ollama e de um navegador.

## Componentes

| Componente | Porta | Serviço | Código |
|---|---|---|---|
| Avatar NEXUS (núcleo 3D + chat) | 8766 | `nexus-avatar.service` | `avatar/` |
| God's Eye View (globo Cesium) | 3001 | `open-eye.service` | `godseye/` |

O avatar responde instantaneamente a intenções comuns (identidade, status,
segurança, globo) e usa o modelo `qwen2.5:0.5b` via Ollama para perguntas
abertas. O globo serve o build de produção do God's Eye (Cesium) na raiz da
porta 3001, sem `vite` e sem Node em tempo de execução.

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
5. adiciona os links de Avatar e God's Eye ao dashboard `/opt/nexus-os/index.html`;
6. acrescenta a seção de uso ao `/home/Salles/LEIA-ME-NEXUS.txt`.

## Uso

- Área de trabalho → **Avatar NEXUS** ou **God's Eye View 3D**.
- Direto no navegador: <http://127.0.0.1:8766> e <http://127.0.0.1:3001>.
- Em 2 GB de RAM, use **um app 3D por vez** para manter a fluidez.

## Diagnóstico

```sh
systemctl status nexus-avatar open-eye
journalctl -u nexus-avatar -n 40 --no-pager
journalctl -u open-eye -n 40 --no-pager
curl -s http://127.0.0.1:8766/api/status
```

Histórico do avatar: `/var/lib/nexus-os/avatar/events.jsonl` (local, sem telemetria).
