namespace NexusDesktop.Modules;

/// <summary>Module start capability used by the desktop presenter.</summary>
internal interface IModuleLauncher : IDisposable
{
    bool IsGodseyeRunning { get; }

    bool IsSaturnRunning { get; }

    bool IsJarvisInstalled { get; }

    string JarvisInstallerPath { get; }

    void EnsureJarvisSupported();

    void StartJarvisInstaller();

    Task<ModuleLaunchResult> StartGodseyeAsync();

    Task<ModuleLaunchResult> StartSaturnAsync();

    Task<ModuleLaunchResult> StartJarvisAsync();
}
