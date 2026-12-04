namespace NexusDesktop;

/// <summary>Everything the presenter needs from the main window; keeps presenter logic testable.</summary>
internal interface IDesktopView
{
    /// <summary>Returns the WebView2 initialization failure, or null when the browser is ready.</summary>
    Task<string?> InitializeBrowserAsync();

    bool Navigate(string url);

    bool NavigateToFile(string path);

    void SetStatus(string status);

    void Log(string message);

    void ShowError(string message);

    bool ConfirmJarvisInstall();

    void ShowWebView2Required();
}
