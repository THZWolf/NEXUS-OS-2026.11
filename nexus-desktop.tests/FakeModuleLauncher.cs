using NexusDesktop.Modules;

namespace NexusDesktop.Tests;

/// <summary>Scripted module launcher: no processes are ever started.</summary>
internal sealed class FakeModuleLauncher : IModuleLauncher
{
    public bool GodseyeRunning { get; set; }

    public bool SaturnRunning { get; set; }

    public bool JarvisInstalled { get; set; }

    public bool JarvisSupported { get; set; } = true;

    public string JarvisInstallerPath { get; set; } = Path.Combine(Path.GetTempPath(), "nexus-missing-installer.ps1");

    public ModuleLaunchResult? GodseyeResult { get; set; }

    public ModuleLaunchResult? SaturnResult { get; set; }

    public ModuleLaunchResult? JarvisResult { get; set; }

    public Exception? GodseyeError { get; set; }

    public Exception? SaturnError { get; set; }

    public Exception? JarvisError { get; set; }

    public int GodseyeStartCount { get; private set; }

    public int SaturnStartCount { get; private set; }

    public int JarvisStartCount { get; private set; }

    public int JarvisInstallerStartCount { get; private set; }

    public bool Disposed { get; private set; }

    public bool IsGodseyeRunning => GodseyeRunning;

    public bool IsSaturnRunning => SaturnRunning;

    public bool IsJarvisInstalled => JarvisInstalled;

    public void EnsureJarvisSupported()
    {
        if (!JarvisSupported)
            throw new ModuleLaunchException("OpenJarvis requer Windows x64 nesta distribuição.");
    }

    public void StartJarvisInstaller() => JarvisInstallerStartCount++;

    public Task<ModuleLaunchResult> StartGodseyeAsync()
    {
        GodseyeStartCount++;
        if (GodseyeError is not null) return Task.FromException<ModuleLaunchResult>(GodseyeError);
        if (GodseyeResult is null) return Task.FromException<ModuleLaunchResult>(
            new ModuleLaunchException("Nenhum resultado de teste configurado para Godseye."));
        return Task.FromResult(GodseyeResult);
    }

    public Task<ModuleLaunchResult> StartSaturnAsync()
    {
        SaturnStartCount++;
        if (SaturnError is not null) return Task.FromException<ModuleLaunchResult>(SaturnError);
        if (SaturnResult is null) return Task.FromException<ModuleLaunchResult>(
            new ModuleLaunchException("Nenhum resultado de teste configurado para Saturn."));
        return Task.FromResult(SaturnResult);
    }

    public Task<ModuleLaunchResult> StartJarvisAsync()
    {
        JarvisStartCount++;
        if (JarvisError is not null) return Task.FromException<ModuleLaunchResult>(JarvisError);
        if (JarvisResult is null) return Task.FromException<ModuleLaunchResult>(
            new ModuleLaunchException("Nenhum resultado de teste configurado para OpenJarvis."));
        return Task.FromResult(JarvisResult);
    }

    public void Dispose() => Disposed = true;
}
