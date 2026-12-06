# VM de validação — NEXUS OS 2026.11

Configuração usada para validar o Avatar 3D, o God's Eye View e o dashboard.

## Hardware virtual

| Item | Valor |
|---|---|
| Hipervisor | VirtualBox 7.2 |
| Nome da VM | `NEXUS-NEW` |
| RAM | 2048 MB |
| vCPUs | 2 |
| Swap | 1 GB (`/swapfile`) |
| Disco | 20 GB (VDI; ~16 GB de filesystem) |
| Vídeo | VMSVGA, 128 MB, sem aceleração 3D |
| Rede | NAT com encaminhamento SSH `127.0.0.1:2222 → 22` |

Sem aceleração 3D, o WebGL do Firefox roda por software — suficiente para o
avatar e para o globo, mas com FPS moderado.

## Sistema

- Debian 12 (bookworm), XFCE, Firefox ESR
- Usuário desktop: `Salles` (senha definida na instalação; não versionada)
- Ollama em `127.0.0.1:11434` com `qwen2.5:0.5b` (contexto 1024)
- Relógio via `systemd-timesyncd`

## Serviços

| Serviço | Porta | Executa como | Unit |
|---|---|---|---|
| Avatar NEXUS | 8766 | `Salles` | `/etc/systemd/system/nexus-avatar.service` |
| God's Eye View | 3001 | `Salles` | `/etc/systemd/system/open-eye.service` |
| Ollama | 11434 | `ollama` | `ollama.service` |

Os dois serviços do módulo 3D são `enabled` no `multi-user.target` e sobem
automaticamente após o boot (validado com reboot completo).

## Caminhos

- App do avatar: `/opt/nexus-os/avatar/`
- Servidor do globo: `/opt/nexus-os/godseye-server.py`
- Build do globo: `/var/lib/nexus-os/godseye/dist/`
- Histórico do avatar: `/var/lib/nexus-os/avatar/events.jsonl`
- Dashboard: `/opt/nexus-os/index.html`
- Guia do usuário: `/home/Salles/LEIA-ME-NEXUS.txt`
- Ícones: `/usr/share/nexus/`
- Lançadores: `/usr/local/bin/nexus-avatar`, `/usr/local/bin/nexus-gods-eye`,
  `/usr/local/bin/nexus-dashboard`, `/usr/local/bin/nexus-doctor`

## Diagnóstico

```sh
nexus-doctor
nexus-doctor --json
sudo nexus-doctor --fix
```

Verificações manuais:

```sh
systemctl status nexus-avatar open-eye
journalctl -u nexus-avatar -n 40 --no-pager
journalctl -u open-eye -n 40 --no-pager
curl -s http://127.0.0.1:8766/api/status
curl -s http://127.0.0.1:8766/api/diagnostics
curl -s http://127.0.0.1:3001/health
free -m
```

## Resultados da última validação

- `nexus-doctor`: 9/9 verificações OK após o boot.
- Avatar: WebGL2 ativo, globo online, zero erros de console/rede.
- Chat local: identidade, status, projeto, instalação, data/hora, disco, CPU,
  segurança e diagnóstico em **0 ms**, sem tocar no modelo.
- Modelo `qwen2.5:0.5b`: **~2,5 a 5 s** com modelo carregado; primeira resposta
  a frio em 20–60 s. O pré-aquecimento no boot deixa o modelo pronto em ~20 s.
- Dashboard: dados ao vivo (RAM, disco, uptime, modelo, serviços e checks),
  sem erros de console.
- God's Eye: Terra renderizada no Firefox ESR, sem erros de console/rede.
- RAM em repouso com avatar + Ollama carregado: ~870 MB de 1967 MB.

## Dicas de desempenho

- Abra **um app 3D por vez** (avatar ou globo) para evitar swap.
- A primeira resposta do modelo pode levar 20–60 s; depois fica em ~3–8 s.
- Feche abas antigas do Firefox antes de abrir o globo.
- Para liberar RAM rapidamente: `pkill -x firefox-esr`.
- Se o modelo ficar ocupado, o avatar responde 503 em até 8 s em vez de
  enfileirar requisições por minutos.
