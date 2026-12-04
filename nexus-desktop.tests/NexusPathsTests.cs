using NexusDesktop.Modules;

namespace NexusDesktop.Tests;

public sealed class NexusPathsTests
{
    [Fact]
    public void Module_and_runtime_paths_live_beside_the_executable()
    {
        var paths = NexusPaths.Default;
        var baseDirectory = AppContext.BaseDirectory;

        Assert.Equal(baseDirectory, paths.BaseDirectory);
        Assert.Equal(Path.Combine(baseDirectory, "modules"), paths.ModulesDirectory);
        Assert.Equal(Path.Combine(baseDirectory, "modules", "nexus", "index.html"), paths.DashboardPage);
        Assert.Equal(Path.Combine(baseDirectory, "modules", "nexus", "security-center.html"), paths.SecurityCenterPage);
        Assert.Equal(Path.Combine(baseDirectory, "modules", "godseye"), paths.GodseyeDirectory);
        Assert.Equal(Path.Combine(baseDirectory, "modules", "godseye", "server", "index.mjs"), paths.GodseyeServer);
        Assert.Equal(Path.Combine(baseDirectory, "modules", "sat_bench.py"), paths.SaturnScript);
        Assert.Equal(Path.Combine(baseDirectory, "modules", "openjarvis", "install.ps1"), paths.JarvisInstaller);
    }

    [Fact]
    public void Bundled_runtimes_use_the_runtime_folder()
    {
        var paths = NexusPaths.Default;

        Assert.Equal(Path.Combine(AppContext.BaseDirectory, "runtime", "node.exe"), paths.NodeExecutable);
        Assert.Equal(Path.Combine(AppContext.BaseDirectory, "runtime", "python", "python.exe"), paths.PythonExecutable);
    }
}

public sealed class NexusPathsJarvisHomeTests : IDisposable
{
    private readonly string? _previousHome = Environment.GetEnvironmentVariable("OPENJARVIS_HOME");

    [Fact]
    public void Openjarvis_home_environment_variable_wins()
    {
        var home = Directory.CreateTempSubdirectory("nexus-home-").FullName;
        try
        {
            Environment.SetEnvironmentVariable("OPENJARVIS_HOME", home);

            Assert.Equal(home, NexusPaths.Default.JarvisHome);
            Assert.Equal(Path.Combine(home, "src"), NexusPaths.Default.JarvisSource);
        }
        finally
        {
            Directory.Delete(home, recursive: true);
        }
    }

    [Fact]
    public void Unset_or_blank_openjarvis_home_falls_back_to_local_app_data()
    {
        Environment.SetEnvironmentVariable("OPENJARVIS_HOME", null);
        var expected = Path.Combine(
            Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
            "OpenJarvis");
        Assert.Equal(expected, NexusPaths.Default.JarvisHome);

        Environment.SetEnvironmentVariable("OPENJARVIS_HOME", "   ");
        Assert.Equal(expected, NexusPaths.Default.JarvisHome);
    }

    public void Dispose() => Environment.SetEnvironmentVariable("OPENJARVIS_HOME", _previousHome);
}
