using NexusDesktop.Modules;
using System.Diagnostics;
using System.Net;
using System.Net.Sockets;

namespace NexusDesktop.Tests;

public sealed class ServiceProcessesTests
{
    [Fact]
    public void Unknown_service_is_not_running()
    {
        using var processes = new ServiceProcesses();

        Assert.False(processes.IsRunning("missing"));
    }

    [Fact]
    public void Started_process_is_running_until_stopped()
    {
        using var processes = new ServiceProcesses();

        processes.Start("service", LongRunningProcess());
        Assert.True(processes.IsRunning("service"));

        processes.Stop("service");
        Assert.False(processes.IsRunning("service"));
    }

    [Fact]
    public void Dispose_stops_every_owned_process()
    {
        var processes = new ServiceProcesses();
        processes.Start("first", LongRunningProcess());
        processes.Start("second", LongRunningProcess());

        processes.Dispose();

        Assert.False(processes.IsRunning("first"));
        Assert.False(processes.IsRunning("second"));
    }

    [Fact]
    public async Task Waiting_on_an_unstarted_service_fails()
    {
        using var processes = new ServiceProcesses(TimeSpan.FromMilliseconds(5), readinessAttempts: 1);

        await Assert.ThrowsAsync<InvalidOperationException>(
            () => processes.WaitUntilListeningAsync("missing", ReserveClosedPort()));
    }

    [Fact]
    public async Task Waiting_for_a_port_that_never_opens_times_out()
    {
        using var processes = new ServiceProcesses(TimeSpan.FromMilliseconds(10), readinessAttempts: 2);
        processes.Start("service", LongRunningProcess());

        await Assert.ThrowsAsync<TimeoutException>(
            () => processes.WaitUntilListeningAsync("service", ReserveClosedPort()));
    }

    [Fact]
    public async Task Waiting_returns_once_the_port_accepts_connections()
    {
        using var processes = new ServiceProcesses();
        processes.Start("service", LongRunningProcess());

        var listener = new TcpListener(IPAddress.Loopback, 0);
        listener.Start();
        try
        {
            var port = ((IPEndPoint)listener.LocalEndpoint).Port;

            await processes.WaitUntilListeningAsync("service", port);
        }
        finally
        {
            listener.Stop();
        }
    }

    [Fact]
    public async Task Waiting_reports_when_the_owned_process_exits()
    {
        using var processes = new ServiceProcesses();
        processes.Start("service", ServiceProcesses.CreateHidden("cmd.exe", "/c exit 3", Path.GetTempPath()));

        var deadline = DateTime.UtcNow.AddSeconds(10);
        while (processes.IsRunning("service") && DateTime.UtcNow < deadline) await Task.Delay(25);

        var ex = await Assert.ThrowsAsync<InvalidOperationException>(
            () => processes.WaitUntilListeningAsync("service", ReserveClosedPort()));

        Assert.StartsWith("Processo encerrou com código", ex.Message);
    }

    [Fact]
    public void Hidden_start_info_uses_supplied_environment_variables()
    {
        var startInfo = ServiceProcesses.CreateHidden("node.exe", "server/index.mjs", "C:\\nexus", ("PORT", "4173"));

        Assert.False(startInfo.UseShellExecute);
        Assert.True(startInfo.CreateNoWindow);
        Assert.Equal(ProcessWindowStyle.Hidden, startInfo.WindowStyle);
        Assert.Equal("C:\\nexus", startInfo.WorkingDirectory);
        Assert.Equal("4173", startInfo.Environment["PORT"]);
    }

    private static ProcessStartInfo LongRunningProcess() =>
        ServiceProcesses.CreateHidden("powershell.exe", "-NoProfile -Command \"Start-Sleep -Seconds 60\"", Path.GetTempPath());

    private static int ReserveClosedPort()
    {
        var listener = new TcpListener(IPAddress.Loopback, 0);
        listener.Start();
        var port = ((IPEndPoint)listener.LocalEndpoint).Port;
        listener.Stop();
        return port;
    }
}
