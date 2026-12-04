using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.WinForms;
using NexusDesktop.Modules;
using System.ComponentModel;
using System.Windows.Forms;

namespace NexusDesktop.UI;

internal sealed class LocalServiceRequestedEventArgs(int port) : EventArgs
{
    public int Port { get; } = port;
}

/// <summary>Embedded WebView2 host that delegates navigation policy decisions to its owner.</summary>
internal sealed class ModuleBrowser : Panel
{
    private readonly WebView2 _view = new()
    {
        Dock = DockStyle.Fill,
        DefaultBackgroundColor = AppTheme.Background,
    };

    public ModuleBrowser()
    {
        BackColor = AppTheme.Background;
        Controls.Add(_view);
    }

    /// <summary>Called for every navigation. Defaults to allowing it.</summary>
    [DesignerSerializationVisibility(DesignerSerializationVisibility.Hidden)]
    public Func<Uri, NavigationDecision>? NavigationFilter { get; set; }

    public bool IsReady => _view.CoreWebView2 is not null;

    public event EventHandler? ExternalNavigationBlocked;
    public event EventHandler? OpenJarvisRequested;
    public event EventHandler<LocalServiceRequestedEventArgs>? LocalServiceRequested;

    /// <summary>Creates the WebView2 environment and subscribes to navigation. Throws when WebView2 is unavailable.</summary>
    public async Task InitializeAsync()
    {
        await _view.EnsureCoreWebView2Async();
        _view.CoreWebView2.NavigationStarting += OnNavigationStarting;
    }

    public bool Navigate(string url)
    {
        if (_view.CoreWebView2 is null) return false;
        _view.CoreWebView2.Navigate(url);
        return true;
    }

    public bool NavigateToFile(string path)
    {
        if (_view.CoreWebView2 is null) return false;
        _view.CoreWebView2.Navigate(new Uri(path).AbsoluteUri);
        return true;
    }

    private void OnNavigationStarting(object? sender, CoreWebView2NavigationStartingEventArgs e)
    {
        if (!Uri.TryCreate(e.Uri, UriKind.Absolute, out var uri)) return;

        var decision = NavigationFilter?.Invoke(uri) ?? NavigationDecision.Allow;
        switch (decision.Action)
        {
            case NavigationAction.BlockExternal:
                e.Cancel = true;
                ExternalNavigationBlocked?.Invoke(this, EventArgs.Empty);
                break;
            case NavigationAction.OpenJarvis:
                e.Cancel = true;
                OpenJarvisRequested?.Invoke(this, EventArgs.Empty);
                break;
            case NavigationAction.StartLocalService:
                e.Cancel = true;
                LocalServiceRequested?.Invoke(this, new LocalServiceRequestedEventArgs(decision.Port));
                break;
        }
    }
}
