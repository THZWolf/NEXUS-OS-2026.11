using NexusDesktop.Modules;
using NexusDesktop.UI;
using System.Drawing;
using System.Windows.Forms;

namespace NexusDesktop;

/// <summary>Main window. Builds the UI and forwards every decision to <see cref="DesktopPresenter"/>.</summary>
internal sealed class DesktopForm : Form, IDesktopView
{
    private const string InitialLog = "Nexus Desktop iniciado. Selecione um módulo; as páginas são exibidas dentro desta janela.";
    private const string JarvisInstallPrompt = "A instalação do OpenJarvis baixa componentes e compila o runtime nativo. Ela requer internet, Python 3.10–3.13, Git e ferramentas C++ da Microsoft. Deseja iniciar a instalação?";
    private const string WebView2RequiredMessage = "O Nexus Desktop precisa do Microsoft Edge WebView2 Runtime para mostrar os módulos dentro do app. Instale o WebView2 Evergreen Runtime e abra o Nexus novamente.";

    private readonly ModuleToolbar _toolbar = new();
    private readonly ModuleBrowser _browser = new();
    private readonly StatusLogPanel _statusLog = new();
    private readonly DesktopPresenter _presenter;

    public DesktopForm()
    {
        Text = "NexusDesktopOS · Windows";
        Size = new Size(1120, 780);
        MinimumSize = new Size(760, 560);
        StartPosition = FormStartPosition.CenterScreen;
        BackColor = AppTheme.Background;
        ForeColor = AppTheme.Foreground;
        Font = AppTheme.BaseFont;

        _presenter = new DesktopPresenter(this);
        BuildUi();
        ConfigureNavigationPolicy();
        WireEvents();

        Log(InitialLog);
    }

    private void BuildUi()
    {
        var root = new TableLayoutPanel { Dock = DockStyle.Fill, Padding = new Padding(18), ColumnCount = 1, RowCount = 5 };
        root.RowStyles.Add(new RowStyle(SizeType.AutoSize));
        root.RowStyles.Add(new RowStyle(SizeType.AutoSize));
        root.RowStyles.Add(new RowStyle(SizeType.AutoSize));
        root.RowStyles.Add(new RowStyle(SizeType.Percent, 100));
        root.RowStyles.Add(new RowStyle(SizeType.Absolute, 92));
        Controls.Add(root);

        root.Controls.Add(new Label
        {
            Text = "NEXUS DESKTOPOS",
            AutoSize = true,
            Font = AppTheme.TitleFont,
            ForeColor = AppTheme.Accent,
        });
        root.Controls.Add(new Label
        {
            Text = "Security Center, Workspace Nexus e módulos locais para Windows, sem máquina virtual ou navegador externo.",
            AutoSize = true,
            ForeColor = AppTheme.MutedForeground,
            Margin = new Padding(0, 4, 0, 12),
        });
        root.Controls.Add(_toolbar);
        root.Controls.Add(_browser);
        root.Controls.Add(_statusLog);
    }

    private void ConfigureNavigationPolicy() => _browser.NavigationFilter = _presenter.Decide;

    private void WireEvents()
    {
        _toolbar.SecurityCenterRequested += (_, _) => _presenter.ShowSecurityCenter();
        _toolbar.DashboardRequested += (_, _) => _presenter.ShowDashboard();
        _toolbar.GodseyeRequested += async (_, _) => await _presenter.StartLocalServiceAsync(ModuleLauncher.GodseyePort);
        _toolbar.SaturnRequested += async (_, _) => await _presenter.StartLocalServiceAsync(ModuleLauncher.SaturnPort);
        _toolbar.OpenJarvisRequested += async (_, _) => await _presenter.OpenJarvisAsync();

        _browser.ExternalNavigationBlocked += (_, _) => _presenter.OnExternalNavigationBlocked();
        _browser.OpenJarvisRequested += async (_, _) => await _presenter.OpenJarvisAsync();
        _browser.LocalServiceRequested += async (_, e) => await _presenter.StartLocalServiceAsync(e.Port);

        Shown += async (_, _) => await _presenter.OnShownAsync();
        FormClosing += (_, _) => _presenter.Dispose();
    }

    public async Task<string?> InitializeBrowserAsync()
    {
        try
        {
            await _browser.InitializeAsync();
            return null;
        }
        catch (Exception ex)
        {
            return ex.Message;
        }
    }

    public bool Navigate(string url) => _browser.Navigate(url);

    public bool NavigateToFile(string path) => _browser.NavigateToFile(path);

    public void SetStatus(string status) => _statusLog.Status = status;

    public void Log(string message) => _statusLog.Write(message);

    public void ShowError(string message)
    {
        SetStatus("Ação não concluída");
        Log(message);
        MessageBox.Show(this, message, "Nexus Desktop", MessageBoxButtons.OK, MessageBoxIcon.Warning);
    }

    public bool ConfirmJarvisInstall() =>
        MessageBox.Show(this, JarvisInstallPrompt, "Configurar OpenJarvis", MessageBoxButtons.YesNo, MessageBoxIcon.Question) == DialogResult.Yes;

    public void ShowWebView2Required() =>
        MessageBox.Show(this, WebView2RequiredMessage, "Componente necessário", MessageBoxButtons.OK, MessageBoxIcon.Information);
}
