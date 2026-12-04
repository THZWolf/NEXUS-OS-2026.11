# Nexus OS Setup

This Windows installer is `NexusDesktopOS-Security-Setup-2026.10.exe`. It bundles an x86 setup and x86/x64 launchers, the Windows Security Center and Nexus Workspace, plus Godseye, Saturn, Node/npm, and the optional OpenJarvis setup files. One app window hosts the pages through Microsoft Edge WebView2. It installs into a selected folder on C: or D:, chooses the matching launcher, creates Start Menu and optional desktop shortcuts, and can open the app when setup finishes. Godseye and Saturn run directly on Windows; the Linux security catalog is informational and its Linux-only tools are not installed on Windows. No VM, ISO boot, external browser, or Hyper-V is used. WebView2 Evergreen Runtime must be present on the computer.

Build on Windows from this folder:

```powershell
.\Build-Setup.ps1
```

The script compiles x86 and x64 launchers plus an x86 setup, packages the Security Center and project modules, and writes the complete setup executable to `NexusDesktopOS-Security-Setup-2026.10.exe` in this folder. Godseye and Saturn use local loopback services. OpenJarvis performs its own opt-in Windows installation and requires its upstream prerequisites.
