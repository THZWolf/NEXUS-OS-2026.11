namespace NexusDesktop.Modules;

/// <summary>Filesystem layout of the installed app, abstracted so module handling can be tested.</summary>
internal interface INexusPaths
{
    string BaseDirectory { get; }
    string ModulesDirectory { get; }
    string RuntimeDirectory { get; }
    string DashboardPage { get; }
    string SecurityCenterPage { get; }
    string GodseyeDirectory { get; }
    string GodseyeServer { get; }
    string NodeExecutable { get; }
    string PythonExecutable { get; }
    string SaturnScript { get; }
    string JarvisHome { get; }
    string JarvisSource { get; }
    string JarvisInstaller { get; }
    string ResolveUvExecutable();
}

/// <summary>Default layout: single-file exe plus sibling modules/ and runtime/ payload folders.</summary>
internal sealed class NexusPaths : INexusPaths
{
    public static NexusPaths Default { get; } = new();

    public string BaseDirectory => AppContext.BaseDirectory;

    public string ModulesDirectory => Path.Combine(BaseDirectory, "modules");

    public string RuntimeDirectory => Path.Combine(BaseDirectory, "runtime");

    public string DashboardPage => Path.Combine(ModulesDirectory, "nexus", "index.html");

    public string SecurityCenterPage => Path.Combine(ModulesDirectory, "nexus", "security-center.html");

    public string GodseyeDirectory => Path.Combine(ModulesDirectory, "godseye");

    public string GodseyeServer => Path.Combine(GodseyeDirectory, "server", "index.mjs");

    public string NodeExecutable => Path.Combine(RuntimeDirectory, "node.exe");

    public string PythonExecutable => Path.Combine(RuntimeDirectory, "python", "python.exe");

    public string SaturnScript => Path.Combine(ModulesDirectory, "sat_bench.py");

    public string JarvisInstaller => Path.Combine(ModulesDirectory, "openjarvis", "install.ps1");

    public string JarvisHome
    {
        get
        {
            var configured = Environment.GetEnvironmentVariable("OPENJARVIS_HOME");
            return string.IsNullOrWhiteSpace(configured)
                ? Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "OpenJarvis")
                : configured;
        }
    }

    public string JarvisSource => Path.Combine(JarvisHome, "src");

    /// <summary>First uv.exe found in the OpenJarvis home, the user's local bin, or on PATH.</summary>
    public string ResolveUvExecutable()
    {
        var bundled = Path.Combine(JarvisHome, "uv.exe");
        if (File.Exists(bundled)) return bundled;

        var userLocal = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.UserProfile), ".local", "bin", "uv.exe");
        return File.Exists(userLocal) ? userLocal : "uv.exe";
    }
}
