# Nexus OS

NexusDesktopOS Security Edition is a defensive-focused Debian amd64 desktop with a Portuguese Security Center for protection, detection, incident response, recovery, privacy, and development. The live image excludes attack, credential-cracking, and wireless-intrusion packages and does not run scans or claim that a system has been audited. The separate Windows app hosts the Nexus dashboard, Godseye, Saturn, and optional OpenJarvis in one window; the Kali Hyper-V Launcher remains a separate utility.

## Conteúdo deste repositório

Código-fonte, scripts, configuração, documentação e capturas do NEXUS OS 2026.11.
O módulo 3D (Avatar + God's Eye) está documentado em
[`docs/MODULO-3D.md`](./docs/MODULO-3D.md) e a VM de validação em
[`docs/VM-NEXUS.md`](./docs/VM-NEXUS.md). Imagens ISO, instaladores `.exe`,
caches e a pasta `Temp/` não são versionados; os scripts em `iso/` e
`nexu-builder/` geram os artefatos de build.

## Included modules

- **NexusDesktopOS Security Center** — Portuguese-language XFCE desktop, custom wallpaper, and a defensive dashboard that distinguishes installed modules from guidance.
- **Defensive monitoring and recovery** — Lynis, Suricata, YARA, ClamAV, AppArmor, Firejail, Wireshark, tcpdump, and forensic tools. Sensors are not started or configured automatically.
- **Security & Privacy / Home & Dev** — Tor, Torsocks, I2P, DNSCrypt Proxy, GPG, KeePassXC, Firefox ESR, Git, and Python. Network privacy services are not started or routed globally by default.
- **OpenJarvis** — official upstream source is pinned as a Git submodule. The opt-in installer selects the local `chat-simple` preset (no agent tools); the runtime and model remain separate downloads.
- **Godseye** — upstream source is pinned as a Git submodule, compiled into the ISO, and served with its API helper on loopback. Live feeds require internet access; certain overlays need user-supplied API keys.
- **Avatar 3D e God's Eye locais** — núcleo holográfico com chat offline (Ollama `qwen2.5:0.5b`) em `http://127.0.0.1:8766`, dashboard ao vivo em `http://127.0.0.1:8766/dashboard` e o build do Godseye servido em `http://127.0.0.1:3001` por serviços systemd, sem Node em execução. O `nexus-doctor` verifica serviços, portas, RAM, disco e modelo. Detalhes em [`nexus-os/AVATAR-E-GODSEYE.md`](./nexus-os/AVATAR-E-GODSEYE.md).
- **Saturn** — local SAT/TSP research benchmark, bundled into the ISO and limited to loopback.
- **NexusDesktopOS for Windows** — single-click Windows setup in `nexus-setup/NexusDesktopOS-Security-Setup-2026.10.exe`; opens the Security Center, Nexus Workspace, and Windows-capable modules directly on the host.
- **Kali Hyper-V Launcher** — Windows-only companion in `kali-hyperv-launcher/`, for creating a Kali VM on a Windows Hyper-V host. It is not part of the Linux image.

This repository integrates both upstream projects as pinned submodules; it does not claim ownership of their code. Refer to each upstream project for its license, dependencies, and update policy. Initialize the submodules after cloning:

```sh
git submodule update --init --recursive
```

## Módulo 3D, dashboard e diagnóstico

O módulo 3D é instalado/reaplicado com:

```sh
sudo bash nexus-os/install-avatar-godseye.sh
```

Depois da instalação:

- **Avatar NEXUS:** <http://127.0.0.1:8766> — cena Three.js, chat offline e
  respostas locais para identidade, status, projeto, instalação, data/hora,
  disco, CPU, segurança, globo e diagnóstico.
- **Dashboard ao vivo:** <http://127.0.0.1:8766/dashboard> — RAM, disco, uptime,
  modelo, serviços e verificações reais; o atalho **NEXUS OS** abre essa página.
- **God's Eye View:** <http://127.0.0.1:3001> — globo Cesium local.
- **Diagnóstico:** `nexus-doctor`, `nexus-doctor --json` e
  `sudo nexus-doctor --fix`. O mesmo relatório fica em
  `GET /api/diagnostics`.

Testes do módulo (68, sem Ollama ou rede externa):

```sh
cd nexus-os/avatar
python3 -m unittest discover -s tests
```

A validação na VM Debian 12 com 2 GB de RAM está em
[`docs/VM-NEXUS.md`](./docs/VM-NEXUS.md); a arquitetura e os endpoints estão em
[`docs/MODULO-3D.md`](./docs/MODULO-3D.md).

## Windows native desktop app

Run `nexus-setup/NexusDesktopOS-Security-Setup-2026.10.exe`, select a folder on C: or D:, and click Install. The setup installs the x86/x64 desktop app, Security Center, Nexus Workspace, and local module runtimes. Godseye and Saturn run on loopback and their pages stay inside the app. OpenJarvis setup is opt-in and requires its upstream Windows prerequisites. The Linux-only defensive modules require the Debian ISO. Microsoft Edge WebView2 Runtime is required to display embedded module pages.

## Install or rebuild the x86_64 ISO

The previous installer remains [NexusOS-13.7.0-amd64.iso](./iso/NexusOS-13.7.0-amd64.iso). Build the defensive live desktop as `iso/NexusDesktopOS-Security-2026.11-amd64.hybrid.iso` on an amd64 Debian host with at least 20 GB free space. The ISO release version is recorded in [`iso/VERSION`](./iso/VERSION), and each build writes a SHA-256 sidecar and build-information file beside the ISO.

To build the full desktop, initialize submodules and install `live-build`, `debian-archive-keyring`, `dctrl-tools`, `squashfs-tools`, `syslinux-common`, `xorriso`, `perl`, `git`, `nodejs`, and `npm`, then run `sudo sh ./nexu-builder/build-iso.sh` from the project root. This requires an amd64 Linux host, root privileges, and network access. For the smaller network installer instead, keep the verified base image at `iso/base/debian-13.7.0-amd64-netinst.iso` and run:

```sh
cd iso
sh ./build-netinst.sh
```

The 2026.11 live image is a hybrid BIOS/MBR ISO and does not include a UEFI boot entry. The netinst variant downloads the desktop and selected defensive packages during installation; OpenJarvis runtime/model downloads remain optional. The live image does not include the separate Kali tool catalog.

## Configure optional modules

- **OpenJarvis:** select **Install OpenJarvis AI** from Applications to run the official installer after an explicit confirmation, or follow [its upstream README](https://github.com/open-jarvis/OpenJarvis). The opt-in setup chooses the upstream `chat-simple` preset, without agent tools. Runtime and models are not installed by the OS installer; local inference needs suitable CPU/GPU memory.
- **Godseye:** open it from the Nexus module hub or Applications menu. It is a local static frontend that visualizes third-party feeds; some services require user-provided keys. Feed availability and terms are controlled by their providers.
- **Saturn:** open the Saturn Benchmark desktop entry. Its server binds to `127.0.0.1:8765` and opens the local UI; it does not expose the benchmark to the network.
- **Kali Hyper-V Launcher:** optional separate Windows utility; it is not required by Nexus Desktop.

## Status and limitations

The generated [NexusDesktopOS network installer](./iso/NexusDesktopOS-Security-2026.10-amd64-netinst.iso) and its SHA-512 sidecar are included in `iso/`. Its BIOS and UEFI boot entries and SHA-512 checksum were checked; the installation flow still needs validation on physical x86_64 hardware. The full live desktop build is configured separately and requires a native Debian amd64 build host. Godseye depends on changing external feeds. OpenJarvis runtime/model installation remains a separate opt-in setup step.

Use geospatial and diagnostic data only for lawful, authorized purposes. Nexus OS does not provide identity tracking or a surveillance service.
