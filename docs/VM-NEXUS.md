# VM de validação — NEXUS OS 2026.11

Configuração usada para validar o Avatar 3D e o God's Eye View.

## Hardware virtual

| Item | Valor |
|---|---|
| Hipervisor | VirtualBox 7.2 |
| Nome da VM | `NEXUS-NEW` |
| RAM | 2048 MB |
| vCPUs | 2 |
| Swap | 1 GB (`/swapfile`) |
| Disco | 20 GB (VDI) |
| Vídeo | VMSVGA, 128 MB, sem aceleração 3D |
| Rede | NAT com encaminhamento SSH `127.0.0.1:2222 → 22` |

Sem aceleração 3D, o WebGL do Firefox roda por software — suficiente para o
avatar e para o globo, mas com FPS moderado.

## Sistema

- Debian 13 (NEXUS OS 2026.11), XFCE, Firefox ESR
- Usuário desktop: `Salles` (senha definida na instalação; não versionada)
- Ollama em `127.0.0.1:11434` com `qwen2.5:0.5b` (contexto 1024)
- Relógio via `systemd-timesyncd`

## Serviços

| Serviço | Porta | Executa como | Unit |
|---|---|---|---|
| Avatar NEXUS | 8766 | `Salles` | `/etc/systemd/system/nexus-avatar.service` |
| God's Eye View | 3001 | `Salles` | `/etc/systemd/system/open-eye.service` |

Ambos são `enabled` no `multi-user.target` e sobem automaticamente após o boot
(validado com reboot completo).

## Caminhos

- App do avatar: `/opt/nexus-os/avatar/`
- Servidor do globo: `/opt/nexus-os/godseye-server.py`
- Build do globo: `/var/lib/nexus-os/godseye/dist/`
- Histórico do avatar: `/var/lib/nexus-os/avatar/events.jsonl`
- Dashboard: `/opt/nexus-os/index.html`
- Guia do usuário: `/home/Salles/LEIA-ME-NEXUS.txt`
- Ícones: `/usr/share/nexus/`
- Lançadores: `/usr/local/bin/nexus-avatar`, `/usr/local/bin/nexus-gods-eye`

## Diagnóstico

```sh
systemctl status nexus-avatar open-eye
journalctl -u nexus-avatar -n 40 --no-pager
journalctl -u open-eye -n 40 --no-pager
curl -s http://127.0.0.1:8766/api/status
curl -s http://127.0.0.1:3001/health
free -m
```

## Dicas de desempenho

- Abra **um app 3D por vez** (avatar ou globo) para evitar swap.
- A primeira resposta do modelo pode levar 20–60 s; depois fica em ~8 s.
- Feche abas antigas do Firefox antes de abrir o globo.
- Para liberar RAM rapidamente: `pkill -x firefox-esr`.
