# Nexus OS CPU + GPU Launcher

Windows Forms launcher for the Nexus OS installer ISO. It creates a Generation 2 Hyper-V VM with a configurable virtual CPU count, memory, and disk, then boots it and opens Hyper-V VMConnect in a separate window. The first boot runs the Nexus OS installer; installation and target disk selection remain interactive.

When the host exposes `Add-VMGpuPartitionAdapter`, the launcher attempts to enable GPU-P. This is an optional Hyper-V host feature, requires compatible Windows/driver/hardware support, and falls back to Hyper-V's virtual display adapter when unavailable. It does not pass a physical GPU through by default or add Windows GPU drivers to the Linux ISO.

Requirements: Windows Pro, Enterprise, or Education with Hyper-V enabled, and administrative permission when creating or starting the VM. Select `iso/NexusOS-13.7.0-amd64.iso` in the launcher.

Build a portable single-file EXE from Windows with .NET 10 SDK:

```powershell
dotnet publish .\NexusCpuGpuLauncher.csproj -c Release
```

Output: `bin/Release/net10.0-windows/win-x64/publish/NexusCpuGpuLauncher.exe`.
