using NexusDesktop.Modules;

namespace NexusDesktop.Tests;

/// <summary>Temp-dir implementation of the install layout; nothing exists unless a test creates it.</summary>
internal sealed class TestPaths : INexusPaths, IDisposable
{
    public TestPaths()
    {
        Root = Directory.CreateTempSubdirectory("nexus-desktop-tests-").FullName;
        ModulesDirectory = Path.Combine(Root, "modules");
        RuntimeDirectory = Path.Combine(Root, "runtime");
        GodseyeDirectory = Path.Combine(ModulesDirectory, "godseye");
        JarvisHome = Path.Combine(Root, "openjarvis-home");
        JarvisSource = Path.Combine(JarvisHome, "src");
    }

    public string Root { get; }

    public string BaseDirectory => Root;

    public string ModulesDirectory { get; }

    public string RuntimeDirectory { get; }

    public string DashboardPage => Path.Combine(ModulesDirectory, "nexus", "index.html");

    public string SecurityCenterPage => Path.Combine(ModulesDirectory, "nexus", "security-center.html");

    public string GodseyeDirectory { get; }

    public string GodseyeServer => Path.Combine(GodseyeDirectory, "server", "index.mjs");

    public string NodeExecutable => Path.Combine(RuntimeDirectory, "node.exe");

    public string PythonExecutable => Path.Combine(RuntimeDirectory, "python", "python.exe");

    public string SaturnScript => Path.Combine(ModulesDirectory, "sat_bench.py");

    public string JarvisHome { get; }

    public string JarvisSource { get; }

    public string JarvisInstaller => Path.Combine(ModulesDirectory, "openjarvis", "install.ps1");

    public string ResolveUvExecutable()
    {
        var bundled = Path.Combine(JarvisHome, "uv.exe");
        return File.Exists(bundled) ? bundled : "uv.exe";
    }

    public string CreateFile(string relativePath)
    {
        var path = Path.Combine(Root, relativePath);
        Directory.CreateDirectory(Path.GetDirectoryName(path)!);
        File.WriteAllText(path, string.Empty);
        return path;
    }

    public string CreateDirectory(string relativePath)
    {
        var path = Path.Combine(Root, relativePath);
        Directory.CreateDirectory(path);
        return path;
    }

    public void Dispose()
    {
        try
        {
            Directory.Delete(Root, recursive: true);
        }
        catch (IOException)
        {
            // Best effort cleanup of the temp tree.
        }
    }
}
