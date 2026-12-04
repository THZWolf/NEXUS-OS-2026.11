using NexusDesktop;
using NexusDesktop.Modules;

namespace NexusDesktop.Tests;

public sealed class DesktopPresenterTests : IDisposable
{
    private readonly TestPaths _paths = new();
    private readonly FakeView _view = new();
    private readonly FakeModuleLauncher _modules = new();

    [Fact]
    public async Task Browser_ready_opens_security_center_and_logs_success()
    {
        _paths.CreateFile("modules/nexus/security-center.html");
        using var presenter = CreatePresenter();

        await presenter.OnShownAsync();

        Assert.Equal(_paths.SecurityCenterPage, Assert.Single(_view.Navigations));
        Assert.Equal("NexusDesktopOS Security Center · local", _view.Status);
        Assert.Contains("Navegador integrado pronto.", _view.LogEntries);
        Assert.Empty(_view.Errors);
    }

    [Fact]
    public async Task Browser_init_failure_reports_component_required()
    {
        _view.BrowserInitializationFailure = "WebView2 ausente";
        using var presenter = CreatePresenter();

        await presenter.OnShownAsync();

        Assert.Equal("WebView2 indisponível", _view.Status);
        Assert.Contains(_view.LogEntries, message =>
            message.Contains("Instale o Microsoft Edge WebView2 Runtime") && message.Contains("WebView2 ausente"));
        Assert.Equal(1, _view.WebView2RequiredCount);
        Assert.Empty(_view.Navigations);
    }

    [Fact]
    public void Security_center_without_payload_reports_missing_page()
    {
        using var presenter = CreatePresenter();

        presenter.ShowSecurityCenter();

        Assert.Equal("NexusDesktopOS Security Center não encontrado. Reinstale o aplicativo.", Assert.Single(_view.Errors));
        Assert.Equal("Ação não concluída", _view.Status);
        Assert.Empty(_view.Navigations);
    }

    [Fact]
    public void Security_center_with_payload_navigates_and_reports_status()
    {
        _paths.CreateFile("modules/nexus/security-center.html");
        using var presenter = CreatePresenter();

        presenter.ShowSecurityCenter();

        Assert.Equal(_paths.SecurityCenterPage, Assert.Single(_view.Navigations));
        Assert.Equal("NexusDesktopOS Security Center · local", _view.Status);
        Assert.Empty(_view.Errors);
    }

    [Fact]
    public void Dashboard_reports_missing_page_and_status()
    {
        using var presenter = CreatePresenter();

        presenter.ShowDashboard();

        Assert.Equal("Painel Nexus não encontrado. Reinstale o Nexus Desktop.", Assert.Single(_view.Errors));
        Assert.Equal("Ação não concluída", _view.Status);
        Assert.Empty(_view.Navigations);
    }

    [Fact]
    public void Dashboard_with_payload_navigates()
    {
        _paths.CreateFile("modules/nexus/index.html");
        using var presenter = CreatePresenter();

        presenter.ShowDashboard();

        Assert.Equal(_paths.DashboardPage, Assert.Single(_view.Navigations));
        Assert.Equal("Workspace Nexus · local", _view.Status);
    }

    [Fact]
    public void Navigation_decision_reflects_module_state()
    {
        using var presenter = CreatePresenter();
        var uri = new Uri("http://127.0.0.1:4173/");

        Assert.Equal(NavigationAction.StartLocalService, presenter.Decide(uri).Action);

        _modules.GodseyeRunning = true;

        Assert.Equal(NavigationAction.Allow, presenter.Decide(uri).Action);
    }

    [Fact]
    public async Task Starting_godseye_navigates_and_reports_status()
    {
        _modules.GodseyeResult = new ModuleLaunchResult(
            "http://127.0.0.1:4173/",
            "Godseye ativo · local",
            "Godseye iniciado no computador e aberto no Nexus Desktop.");
        using var presenter = CreatePresenter();

        await presenter.StartLocalServiceAsync(ModuleLauncher.GodseyePort);

        Assert.Equal(1, _modules.GodseyeStartCount);
        Assert.Equal("http://127.0.0.1:4173/", Assert.Single(_view.Navigations));
        Assert.Equal("Godseye ativo · local", _view.Status);
        Assert.Contains("Godseye iniciado no computador e aberto no Nexus Desktop.", _view.LogEntries);
        Assert.Empty(_view.Errors);
    }

    [Fact]
    public async Task Failing_module_start_reports_error_without_navigation()
    {
        _modules.GodseyeError = new ModuleLaunchException("Não foi possível iniciar Godseye: processo ausente.");
        using var presenter = CreatePresenter();

        await presenter.StartLocalServiceAsync(ModuleLauncher.GodseyePort);

        Assert.Equal("Não foi possível iniciar Godseye: processo ausente.", Assert.Single(_view.Errors));
        Assert.Equal("Ação não concluída", _view.Status);
        Assert.Empty(_view.Navigations);
    }

    [Fact]
    public async Task Module_start_without_ready_browser_reports_not_ready()
    {
        _modules.GodseyeResult = new ModuleLaunchResult("http://127.0.0.1:4173/", "Godseye ativo · local", "ok");
        _view.BrowserReady = false;
        using var presenter = CreatePresenter();

        await presenter.StartLocalServiceAsync(ModuleLauncher.GodseyePort);

        Assert.Equal("O navegador integrado ainda não está pronto.", Assert.Single(_view.Errors));
        Assert.Empty(_view.Navigations);
    }

    [Fact]
    public async Task Unknown_local_service_port_is_ignored()
    {
        using var presenter = CreatePresenter();

        await presenter.StartLocalServiceAsync(12345);

        Assert.Equal(0, _modules.GodseyeStartCount);
        Assert.Equal(0, _modules.SaturnStartCount);
        Assert.Empty(_view.Errors);
    }

    [Fact]
    public async Task Jarvis_install_requires_confirmation()
    {
        _modules.JarvisInstalled = false;
        _modules.JarvisInstallerPath = _paths.CreateFile("modules/openjarvis/install.ps1");
        _view.ConfirmInstall = true;
        using var presenter = CreatePresenter();

        await presenter.OpenJarvisAsync();

        Assert.Equal(1, _view.ConfirmCount);
        Assert.Equal(1, _modules.JarvisInstallerStartCount);
        Assert.Contains(_view.LogEntries, message => message.StartsWith("Instalação OpenJarvis iniciada."));
        Assert.Equal(0, _modules.JarvisStartCount);
    }

    [Fact]
    public async Task Declined_jarvis_install_does_nothing()
    {
        _modules.JarvisInstalled = false;
        _modules.JarvisInstallerPath = _paths.CreateFile("modules/openjarvis/install.ps1");
        _view.ConfirmInstall = false;
        using var presenter = CreatePresenter();

        await presenter.OpenJarvisAsync();

        Assert.Equal(1, _view.ConfirmCount);
        Assert.Equal(0, _modules.JarvisInstallerStartCount);
        Assert.Empty(_view.LogEntries);
    }

    [Fact]
    public async Task Jarvis_without_installer_reports_missing_installer()
    {
        using var presenter = CreatePresenter();

        await presenter.OpenJarvisAsync();

        Assert.Equal("Instalador OpenJarvis não encontrado.", Assert.Single(_view.Errors));
        Assert.Equal(0, _view.ConfirmCount);
    }

    [Fact]
    public async Task Jarvis_on_unsupported_platform_reports_platform_requirement()
    {
        _modules.JarvisSupported = false;
        using var presenter = CreatePresenter();

        await presenter.OpenJarvisAsync();

        Assert.Equal("OpenJarvis requer Windows x64 nesta distribuição.", Assert.Single(_view.Errors));
        Assert.Equal(0, _view.ConfirmCount);
    }

    [Fact]
    public async Task Installed_jarvis_is_started_directly()
    {
        _paths.CreateDirectory("openjarvis-home/src");
        _modules.JarvisInstalled = true;
        _modules.JarvisResult = new ModuleLaunchResult(
            "http://127.0.0.1:5173/",
            "OpenJarvis ativo · local",
            "Interface OpenJarvis aberta dentro do Nexus Desktop (sem navegador externo).");
        using var presenter = CreatePresenter();

        await presenter.OpenJarvisAsync();

        Assert.Equal(1, _modules.JarvisStartCount);
        Assert.Equal("http://127.0.0.1:5173/", Assert.Single(_view.Navigations));
        Assert.Equal("OpenJarvis ativo · local", _view.Status);
        Assert.Equal(0, _view.ConfirmCount);
    }

    [Fact]
    public void Blocked_external_navigation_is_logged()
    {
        using var presenter = CreatePresenter();

        presenter.OnExternalNavigationBlocked();

        Assert.Contains("Navegação externa bloqueada", Assert.Single(_view.LogEntries));
    }

    [Fact]
    public void Disposing_the_presenter_releases_module_services()
    {
        var presenter = CreatePresenter();

        presenter.Dispose();

        Assert.True(_modules.Disposed);
    }

    private DesktopPresenter CreatePresenter() => new(_view, _modules, _paths);

    public void Dispose() => _paths.Dispose();
}
