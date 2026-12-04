using NexusDesktop;

namespace NexusDesktop.Tests;

/// <summary>Records everything the presenter asks the window to do.</summary>
internal sealed class FakeView : IDesktopView
{
    public string? BrowserInitializationFailure { get; set; }

    public bool BrowserReady { get; set; } = true;

    public bool ConfirmInstall { get; set; }

    public int ConfirmCount { get; private set; }

    public int WebView2RequiredCount { get; private set; }

    public string? Status { get; private set; }

    public List<string> StatusChanges { get; } = new();

    public List<string> LogEntries { get; } = new();

    public List<string> Errors { get; } = new();

    public List<string> Navigations { get; } = new();

    public Task<string?> InitializeBrowserAsync() => Task.FromResult(BrowserInitializationFailure);

    public bool Navigate(string url)
    {
        if (!BrowserReady) return false;

        Navigations.Add(url);
        return true;
    }

    public bool NavigateToFile(string path)
    {
        if (!BrowserReady) return false;

        Navigations.Add(path);
        return true;
    }

    public void SetStatus(string status)
    {
        Status = status;
        StatusChanges.Add(status);
    }

    public void Log(string message) => LogEntries.Add(message);

    public void ShowError(string message)
    {
        Errors.Add(message);
        SetStatus("Ação não concluída");
    }

    public bool ConfirmJarvisInstall()
    {
        ConfirmCount++;
        return ConfirmInstall;
    }

    public void ShowWebView2Required() => WebView2RequiredCount++;
}
