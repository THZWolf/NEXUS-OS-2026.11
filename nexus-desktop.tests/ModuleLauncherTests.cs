using NexusDesktop.Modules;

namespace NexusDesktop.Tests;

public sealed class ModuleLauncherTests : IDisposable
{
    private readonly TestPaths _paths = new();

    [Fact]
    public async Task Godseye_reports_platform_requirement()
    {
        using var launcher = CreateLauncher(is64Bit: false);

        var ex = await Assert.ThrowsAsync<ModuleLaunchException>(launcher.StartGodseyeAsync);

        Assert.Equal("Godseye requer Windows x64 nesta distribuição.", ex.Message);
    }

    [Fact]
    public async Task Godseye_reports_missing_payload()
    {
        using var launcher = CreateLauncher();

        var ex = await Assert.ThrowsAsync<ModuleLaunchException>(launcher.StartGodseyeAsync);

        Assert.Equal("Arquivos do Godseye não encontrados. Reinstale o Nexus Desktop.", ex.Message);
    }

    [Fact]
    public async Task Saturn_reports_platform_requirement()
    {
        using var launcher = CreateLauncher(is64Bit: false);

        var ex = await Assert.ThrowsAsync<ModuleLaunchException>(launcher.StartSaturnAsync);

        Assert.Equal("Saturn usa o runtime Python x64 incluído. Instale o Nexus Desktop em Windows x64.", ex.Message);
    }

    [Fact]
    public async Task Saturn_reports_missing_payload()
    {
        using var launcher = CreateLauncher();

        var ex = await Assert.ThrowsAsync<ModuleLaunchException>(launcher.StartSaturnAsync);

        Assert.Equal("Arquivos do Saturn não encontrados. Reinstale o Nexus Desktop.", ex.Message);
    }

    [Fact]
    public void Jarvis_platform_requirement_is_reported_before_install_prompt()
    {
        using var launcher = CreateLauncher(is64Bit: false);

        var ex = Assert.Throws<ModuleLaunchException>(launcher.EnsureJarvisSupported);

        Assert.Equal("OpenJarvis requer Windows x64 nesta distribuição.", ex.Message);
    }

    [Fact]
    public async Task Starting_jarvis_on_unsupported_platform_reports_platform_requirement()
    {
        using var launcher = CreateLauncher(is64Bit: false);

        var ex = await Assert.ThrowsAsync<ModuleLaunchException>(launcher.StartJarvisAsync);

        Assert.Equal("OpenJarvis requer Windows x64 nesta distribuição.", ex.Message);
    }

    [Fact]
    public async Task Starting_jarvis_before_installation_reports_missing_install()
    {
        using var launcher = CreateLauncher();

        var ex = await Assert.ThrowsAsync<ModuleLaunchException>(launcher.StartJarvisAsync);

        Assert.Equal("O OpenJarvis ainda não está instalado.", ex.Message);
    }

    [Fact]
    public void Jarvis_install_status_follows_the_source_directory()
    {
        using var launcher = CreateLauncher();
        Assert.False(launcher.IsJarvisInstalled);

        _paths.CreateDirectory("openjarvis-home/src");

        Assert.True(launcher.IsJarvisInstalled);
    }

    [Fact]
    public void Jarvis_installer_must_exist_before_it_can_run()
    {
        using var launcher = CreateLauncher();

        var ex = Assert.Throws<ModuleLaunchException>(launcher.StartJarvisInstaller);

        Assert.Equal("Instalador OpenJarvis não encontrado.", ex.Message);
        Assert.Equal(_paths.JarvisInstaller, launcher.JarvisInstallerPath);
    }

    [Fact]
    public void Modules_report_not_running_before_they_are_started()
    {
        using var launcher = CreateLauncher();

        Assert.False(launcher.IsGodseyeRunning);
        Assert.False(launcher.IsSaturnRunning);
    }

    public void Dispose() => _paths.Dispose();

    private ModuleLauncher CreateLauncher(bool is64Bit = true) =>
        new(_paths, new ServiceProcesses(), is64Bit);
}
