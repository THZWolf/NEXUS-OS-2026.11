using System.Diagnostics;
using System.Net.Sockets;

namespace NexusDesktop.Modules;

/// <summary>Owns child processes started by the app and waits for their local ports.</summary>
internal sealed class ServiceProcesses : IDisposable
{
    private const int DefaultReadinessAttempts = 100;

    private static readonly TimeSpan DefaultReadinessDelay = TimeSpan.FromMilliseconds(250);

    private readonly Dictionary<string, Process> _owned = new(StringComparer.Ordinal);
    private readonly TimeSpan _readinessDelay;
    private readonly int _readinessAttempts;

    public ServiceProcesses()
        : this(null, DefaultReadinessAttempts)
    {
    }

    public ServiceProcesses(TimeSpan? readinessDelay, int readinessAttempts = DefaultReadinessAttempts)
    {
        _readinessDelay = readinessDelay ?? DefaultReadinessDelay;
        _readinessAttempts = readinessAttempts;
    }

    public bool IsRunning(string name) => _owned.TryGetValue(name, out var process) && process is { HasExited: false };

    public void Start(string name, ProcessStartInfo startInfo)
    {
        Stop(name);
        _owned[name] = Process.Start(startInfo) ?? throw new InvalidOperationException("Processo não iniciou.");
    }

    public async Task WaitUntilListeningAsync(string name, int port)
    {
        for (var attempt = 0; attempt < _readinessAttempts; attempt++)
        {
            if (!_owned.TryGetValue(name, out var process)) throw new InvalidOperationException("Processo não foi iniciado.");
            if (process.HasExited) throw new InvalidOperationException("Processo encerrou com código " + process.ExitCode + ".");

            try
            {
                using var client = new TcpClient();
                await client.ConnectAsync("127.0.0.1", port);
                return;
            }
            catch (SocketException)
            {
                await Task.Delay(_readinessDelay);
            }
        }

        throw new TimeoutException("O serviço não abriu a porta local esperada.");
    }

    public void Stop(string name)
    {
        if (!_owned.Remove(name, out var process)) return;

        try
        {
            if (process is { HasExited: false }) process.Kill(entireProcessTree: true);
        }
        catch
        {
            // The process may have exited between the check and the kill.
        }
        finally
        {
            process.Dispose();
        }
    }

    public void Dispose()
    {
        foreach (var name in _owned.Keys.ToList()) Stop(name);
    }

    public static ProcessStartInfo CreateHidden(string executable, string arguments, string workingDirectory, params (string Key, string Value)[] variables)
    {
        var startInfo = new ProcessStartInfo(executable, arguments)
        {
            WorkingDirectory = workingDirectory,
            UseShellExecute = false,
            CreateNoWindow = true,
            WindowStyle = ProcessWindowStyle.Hidden,
        };

        foreach (var (key, value) in variables) startInfo.Environment[key] = value;
        return startInfo;
    }
}
