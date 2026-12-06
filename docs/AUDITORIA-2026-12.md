# Auditoria e melhorias — dezembro de 2026

Registro da auditoria de ponta a ponta do NEXUS OS 2026.11 na VM `NEXUS-NEW`
(Debian 12, 2 GB de RAM, 2 vCPUs, WebGL por software).

## Escopo testado

- Boot e serviços systemd (`nexus-avatar`, `open-eye`, `ollama`).
- Portas e endpoints HTTP do avatar e do globo.
- Avatar 3D no Firefox ESR: WebGL2, console, rede, chat e histórico.
- God's Eye View: renderização Cesium, console e rede.
- Dashboard: dados exibidos, links e estado dos serviços.
- Ollama: modelo instalado, carregamento, latência e concorrência.
- RAM, swap, disco, uptime e logs.

## Achados

| Área | Achado | Ação |
|---|---|---|
| Dashboard | Cartões de RAM, disco e atividades eram demonstrativos (`SIMULADO`/`DEMO`) | Dashboard ao vivo em `/dashboard`, lendo `/api/status` e `/api/diagnostics` |
| Diagnóstico | Não havia um comando único para verificar o sistema | `nexus-doctor` com 9 verificações, `--json` e `--fix` |
| IA local | Perguntas sobre o projeto, instalação, data/hora, disco e CPU caíam no modelo 0.5b e podiam alucinar | Base de conhecimento local e respostas determinísticas em 0 ms |
| Prompt | Não informava data/hora, disco, CPU nem fatos do projeto | Prompt com contexto local e fatos verificáveis |
| Primeira resposta | Modelo podia levar 20–60 s a frio | Pré-aquecimento automático no boot |
| Concorrência | Requisições simultâneas podiam enfileirar por minutos | Trava de modelo com espera de 8 s e timeout de requisição de 90 s |
| Acesso por túnel | `POST` retornava 403 quando a porta local era diferente de 8766 | Origem de loopback aceita em qualquer porta local |
| UI | Não havia atalho para o dashboard nem sugestão de diagnóstico | Botão **Dashboard** e sugestão **Diagnóstico do sistema** |
| Documentação | Endpoints, doctor e dashboard não estavam documentados | README, `MODULO-3D.md`, `VM-NEXUS.md` e `AVATAR-E-GODSEYE.md` atualizados |

## Resultados após as correções

- `nexus-doctor`: **9/9 OK** (`ram`, `disk`, `ollama`, `model`, `nexus-avatar`,
  `open-eye`, `assets`, `dashboard`, `data`).
- Avatar: WebGL2 ativo, globo online, **zero erros** de console/rede.
- Chat local: **0 ms** para identidade, status, projeto, instalação, data/hora,
  disco, CPU, segurança e diagnóstico.
- Modelo carregado: **~2,5 a 5 s** por resposta; pré-aquecimento em ~20 s no boot.
- Dashboard: RAM, disco, uptime, modelo e verificações reais; **zero erros**.
- God's Eye: Terra renderizada, **zero erros** de console/rede.
- RAM em repouso com avatar + modelo: ~870 MB de 1967 MB.
- Testes: **68/68** no host (Python 3.15) e na VM (Python 3.11).

## Limitações restantes

- `qwen2.5:0.5b` é um modelo pequeno; perguntas abertas ainda podem ter qualidade
  limitada e, ocasionalmente, caracteres de outro alfabeto.
- O God's Eye depende de feeds/tiles externos quando online.
- A VM usa WebGL por software; o FPS é moderado.
- A validação foi feita na VM; falta teste em hardware físico e em instalação
  limpa a partir da ISO.

## Como reproduzir

```sh
# na VM
nexus-doctor
curl -s http://127.0.0.1:8766/api/diagnostics
cd /opt/nexus-os/avatar && python3 -m unittest discover -s tests

# no host, com túnel SSH
ssh -L 8766:127.0.0.1:8766 -L 3001:127.0.0.1:3001 Salles@127.0.0.1 -p 2222
```

Abra <http://127.0.0.1:8766>, <http://127.0.0.1:8766/dashboard> e
<http://127.0.0.1:3001>.
