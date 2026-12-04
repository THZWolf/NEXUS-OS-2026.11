using System.Diagnostics;

namespace NexusDesktop.Modules;

/// <summary>User-facing failure while preparing a module; the message is shown as-is.</summary>
internal sealed class ModuleLaunchException : Exception
{
    public ModuleLaunchException(string message) : base(message) { }

    public ModuleLaunchException(string message, Exception inner) : base(message, inner) { }
}

/// <summary>Where to navigate and what to report once a module is listening.</summary>
internal sealed record ModuleLaunchResult(string Url, string Status, string Message);

/// <summary>Starts Godseye, Saturn and OpenJarvis locally and tracks their lifetime.</summary>
internal sealed class ModuleLauncher : IModuleLauncher
{
    public const int GodseyePort = 4173;
    public const int SaturnPort = 8765;
    public const int JarvisPort = 5173;

    private const string GodseyeService = "godseye";
    private const string SaturnService = "saturn";
    private const string JarvisService = "openjarvis";

    private readonly INexusPaths _paths;
    private readonly ServiceProcesses _processes;
    private readonly bool _is64BitPlatform;

    public ModuleLauncher(
        INexusPaths? paths = null,
        ServiceProcesses? processes = null,
        bool? is64BitPlatform = null)
    {
        _paths = paths ?? NexusPaths.Default;
        _processes = processes ?? new ServiceProcesses();
        _is64BitPlatform = is64BitPlatform ?? Environment.Is64BitOperatingSystem;
    }

    public bool IsGodseyeRunning => _processes.IsRunning(GodseyeService);

    public bool IsSaturnRunning => _processes.IsRunning(SaturnService);

    public bool IsJarvisInstalled => Directory.Exists(_paths.JarvisSource);

    public string JarvisInstallerPath => _paths.JarvisInstaller;

    public async Task<ModuleLaunchResult> StartGodseyeAsync()
    {
        Require64Bit("Godseye requer Windows x64 nesta distribuição.");
        try
        {
            if (!File.Exists(_paths.NodeExecutable) || !File.Exists(_paths.GodseyeServer))
                throw new ModuleLaunchException("Arquivos do Godseye não encontrados. Reinstale o Nexus Desktop.");

            if (!IsGodseyeRunning)
            {
                var startInfo = ServiceProcesses.CreateHidden(
                    _paths.NodeExecutable,
                    "server/index.mjs",
                    _paths.GodseyeDirectory,
                    ("PORT", GodseyePort.ToString()));
                _processes.Start(GodseyeService, startInfo);
            }

            await _processes.WaitUntilListeningAsync(GodseyeService, GodseyePort);
            return new ModuleLaunchResult(
                $"http://127.0.0.1:{GodseyePort}/",
                "Godseye ativo · local",
                "Godseye iniciado no computador e aberto no Nexus Desktop.");
        }
        catch (ModuleLaunchException)
        {
            throw;
        }
        catch (Exception ex)
        {
            throw new ModuleLaunchException("Não foi possível iniciar Godseye: " + ex.Message, ex);
        }
    }

    public async Task<ModuleLaunchResult> StartSaturnAsync()
    {
        Require64Bit("Saturn usa o runtime Python x64 incluído. Instale o Nexus Desktop em Windows x64.");
        try
        {
            if (!File.Exists(_paths.PythonExecutable) || !File.Exists(_paths.SaturnScript))
                throw new ModuleLaunchException("Arquivos do Saturn não encontrados. Reinstale o Nexus Desktop.");

            if (!IsSaturnRunning)
            {
                var startInfo = ServiceProcesses.CreateHidden(
                    _paths.PythonExecutable,
                    "\"" + _paths.SaturnScript + "\"",
                    _paths.ModulesDirectory);
                _processes.Start(SaturnService, startInfo);
            }

            await _processes.WaitUntilListeningAsync(SaturnService, SaturnPort);
            return new ModuleLaunchResult(
                $"http://127.0.0.1:{SaturnPort}/?autostart=1",
                "Saturn Benchmark ativo · local",
                "Saturn iniciado no computador e aberto no Nexus Desktop.");
        }
        catch (ModuleLaunchException)
        {
            throw;
        }
        catch (Exception ex)
        {
            throw new ModuleLaunchException("Não foi possível iniciar Saturn: " + ex.Message, ex);
        }
    }

    public void EnsureJarvisSupported() => Require64Bit("OpenJarvis requer Windows x64 nesta distribuição.");

    public void StartJarvisInstaller()
    {
        var script = _paths.JarvisInstaller;
        if (!File.Exists(script)) throw new ModuleLaunchException("Instalador OpenJarvis não encontrado.");

        Process.Start(new ProcessStartInfo("powershell.exe")
        {
            UseShellExecute = true,
            ArgumentList = { "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", script, "-SkipService" },
        });
    }

    public async Task<ModuleLaunchResult> StartJarvisAsync()
    {
        EnsureJarvisSupported();
        try
        {
            if (!IsJarvisInstalled)
                throw new ModuleLaunchException("O OpenJarvis ainda não está instalado.");

            if (!_processes.IsRunning(JarvisService))
            {
                var startInfo = new ProcessStartInfo(
                    _paths.ResolveUvExecutable(),
                    "run --extra desktop jarvis gui --frontend-port 5173 --api-port 8000 --no-browser")
                {
                    WorkingDirectory = _paths.JarvisSource,
                    UseShellExecute = false,
                    CreateNoWindow = true,
                    WindowStyle = ProcessWindowStyle.Hidden,
                };
                startInfo.Environment["PATH"] = _paths.RuntimeDirectory + Path.PathSeparator
                    + (startInfo.Environment["PATH"] ?? Environment.GetEnvironmentVariable("PATH") ?? "");
                _processes.Start(JarvisService, startInfo);
            }

            await _processes.WaitUntilListeningAsync(JarvisService, JarvisPort);
            return new ModuleLaunchResult(
                $"http://127.0.0.1:{JarvisPort}/",
                "OpenJarvis ativo · local",
                "Interface OpenJarvis aberta dentro do Nexus Desktop (sem navegador externo).");
        }
        catch (ModuleLaunchException)
        {
            throw;
        }
        catch (Exception ex)
        {
            throw new ModuleLaunchException(
                "Não foi possível abrir a interface OpenJarvis. Verifique se a instalação terminou: " + ex.Message,
                ex);
        }
    }

    public void Dispose() => _processes.Dispose();

    private void Require64Bit(string message)
    {
        if (!_is64BitPlatform) throw new ModuleLaunchException(message);
    }
}
