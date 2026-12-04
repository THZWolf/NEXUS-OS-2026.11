namespace NexusDesktop.Modules;

internal enum NavigationAction
{
    Allow,
    BlockExternal,
    OpenJarvis,
    StartLocalService,
}

internal readonly record struct NavigationDecision(NavigationAction Action, int Port = 0)
{
    public static NavigationDecision Allow => new(NavigationAction.Allow);
    public static NavigationDecision BlockExternal => new(NavigationAction.BlockExternal);
    public static NavigationDecision OpenJarvis => new(NavigationAction.OpenJarvis);
    public static NavigationDecision StartService(int port) => new(NavigationAction.StartLocalService, port);
}

/// <summary>Decides how the embedded browser treats a navigation request.</summary>
internal static class NavigationPolicy
{
    public static NavigationDecision Decide(Uri uri, bool godseyeRunning, bool saturnRunning)
    {
        if (uri.Scheme == "nexus" && uri.Host == "openjarvis") return NavigationDecision.OpenJarvis;

        if (uri.Host == "127.0.0.1")
        {
            if (uri.Port == ModuleLauncher.GodseyePort && !godseyeRunning)
                return NavigationDecision.StartService(ModuleLauncher.GodseyePort);
            if (uri.Port == ModuleLauncher.SaturnPort && !saturnRunning)
                return NavigationDecision.StartService(ModuleLauncher.SaturnPort);
            return NavigationDecision.Allow;
        }

        return uri.Scheme is "http" or "https" ? NavigationDecision.BlockExternal : NavigationDecision.Allow;
    }
}
