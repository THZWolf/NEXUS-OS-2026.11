using NexusDesktop.Modules;

namespace NexusDesktop;

/// <summary>Application logic for the main window, independent of WinForms and WebView2.</summary>
internal sealed class DesktopPresenter : IDisposable
{
    private readonly IDesktopView _view;
    private readonly IModuleLauncher _modules;
    private readonly INexusPaths _paths;

    public DesktopPresenter(IDesktopView view, IModuleLauncher? modules = null, INexusPaths? paths = null)
    {
        _view = view;
        _modules = modules ?? new ModuleLauncher();
        _paths = paths ?? NexusPaths.Default;
    }

    public void ShowDashboard() =>
        ShowLocalPage(
            _paths.DashboardPage,
            "Painel Nexus não encontrado. Reinstale o Nexus Desktop.",
            "Workspace Nexus · local");

    public void ShowSecurityCenter() =>
        ShowLocalPage(
            _paths.SecurityCenterPage,
            "NexusDesktopOS Security Center não encontrado. Reinstale o aplicativo.",
            "NexusDesktopOS Security Center · local");

    /// <summary>Navigation decision for a URL, reflecting whether local modules are already running.</summary>
    public NavigationDecision Decide(Uri uri) =>
        NavigationPolicy.Decide(uri, _modules.IsGodseyeRunning, _modules.IsSaturnRunning);

    public void OnExternalNavigationBlocked() =>
        _view.Log("Navegação externa bloqueada; este workspace mantém os módulos nesta janela.");

    public async Task OnShownAsync()
    {
        var failure = await _view.InitializeBrowserAsync();
        if (failure is null)
        {
            ShowSecurityCenter();
            _view.Log("Navegador integrado pronto.");
            return;
        }

        _view.SetStatus("WebView2 indisponível");
        _view.Log("Instale o Microsoft Edge WebView2 Runtime para usar as telas integradas. " + failure);
        _view.ShowWebView2Required();
    }

    public Task StartLocalServiceAsync(int port) => port switch
    {
        ModuleLauncher.GodseyePort => LaunchAsync(_modules.StartGodseyeAsync),
        ModuleLauncher.SaturnPort => LaunchAsync(_modules.StartSaturnAsync),
        _ => Task.CompletedTask,
    };

    public async Task OpenJarvisAsync()
    {
        try
        {
            _modules.EnsureJarvisSupported();
        }
        catch (ModuleLaunchException ex)
        {
            _view.ShowError(ex.Message);
            return;
        }

        if (!_modules.IsJarvisInstalled)
        {
            if (!File.Exists(_modules.JarvisInstallerPath))
            {
                _view.ShowError("Instalador OpenJarvis não encontrado.");
                return;
            }

            if (!_view.ConfirmJarvisInstall()) return;

            try
            {
                _modules.StartJarvisInstaller();
            }
            catch (ModuleLaunchException ex)
            {
                _view.ShowError(ex.Message);
                return;
            }

            _view.Log("Instalação OpenJarvis iniciada. Após concluir, clique novamente para abrir a interface aqui.");
            return;
        }

        await LaunchAsync(_modules.StartJarvisAsync);
    }

    public void Dispose() => _modules.Dispose();

    private async Task LaunchAsync(Func<Task<ModuleLaunchResult>> start)
    {
        try
        {
            var result = await start();
            if (!_view.Navigate(result.Url))
            {
                _view.ShowError("O navegador integrado ainda não está pronto.");
                return;
            }

            _view.SetStatus(result.Status);
            _view.Log(result.Message);
        }
        catch (ModuleLaunchException ex)
        {
            _view.ShowError(ex.Message);
        }
    }

    private void ShowLocalPage(string path, string missingMessage, string status)
    {
        if (!File.Exists(path))
        {
            _view.ShowError(missingMessage);
            return;
        }

        if (_view.NavigateToFile(path)) _view.SetStatus(status);
    }
}
