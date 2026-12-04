using NexusDesktop.Modules;

namespace NexusDesktop.Tests;

public sealed class NavigationPolicyTests
{
    [Fact]
    public void Open_jarvis_scheme_requests_install_handler()
    {
        var decision = Decide("nexus://openjarvis");

        Assert.Equal(NavigationAction.OpenJarvis, decision.Action);
    }

    [Theory]
    [InlineData("http://example.com")]
    [InlineData("https://example.com/path?q=1")]
    [InlineData("http://example.com:8080/")]
    [InlineData("https://localhost:9000/")]
    public void External_web_navigation_is_blocked(string url)
    {
        var decision = Decide(url);

        Assert.Equal(NavigationAction.BlockExternal, decision.Action);
    }

    [Theory]
    [InlineData("file:///C:/nexus/modules/nexus/index.html")]
    [InlineData("about:blank")]
    [InlineData("data:text/plain,hello")]
    public void Non_web_navigation_is_allowed(string url)
    {
        var decision = Decide(url);

        Assert.Equal(NavigationAction.Allow, decision.Action);
    }

    [Fact]
    public void Godseye_is_started_when_its_local_port_is_requested_and_it_is_stopped()
    {
        var decision = Decide("http://127.0.0.1:4173/", godseyeRunning: false);

        Assert.Equal(NavigationAction.StartLocalService, decision.Action);
        Assert.Equal(ModuleLauncher.GodseyePort, decision.Port);
    }

    [Fact]
    public void Godseye_is_allowed_when_already_running()
    {
        var decision = Decide("http://127.0.0.1:4173/", godseyeRunning: true);

        Assert.Equal(NavigationAction.Allow, decision.Action);
    }

    [Fact]
    public void Saturn_is_started_when_its_local_port_is_requested_and_it_is_stopped()
    {
        var decision = Decide("http://127.0.0.1:8765/?autostart=1", saturnRunning: false);

        Assert.Equal(NavigationAction.StartLocalService, decision.Action);
        Assert.Equal(ModuleLauncher.SaturnPort, decision.Port);
    }

    [Fact]
    public void Saturn_is_allowed_when_already_running()
    {
        var decision = Decide("http://127.0.0.1:8765/?autostart=1", saturnRunning: true);

        Assert.Equal(NavigationAction.Allow, decision.Action);
    }

    [Fact]
    public void Other_loopback_ports_are_allowed()
    {
        var decision = Decide("http://127.0.0.1:8080/health");

        Assert.Equal(NavigationAction.Allow, decision.Action);
    }

    [Fact]
    public void Godseye_port_on_another_host_is_blocked()
    {
        var decision = Decide("http://192.168.1.10:4173/");

        Assert.Equal(NavigationAction.BlockExternal, decision.Action);
    }

    private static NavigationDecision Decide(string url, bool godseyeRunning = false, bool saturnRunning = false) =>
        NavigationPolicy.Decide(new Uri(url), godseyeRunning, saturnRunning);
}
