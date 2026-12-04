namespace NexusSetup;

internal static class Program
{
    [STAThread]
    private static void Main(string[] args)
    {
        ApplicationConfiguration.Initialize();
        var destination = args.Length >= 2 && args[0] == "--destination" ? args[1] : null;
        Application.Run(new SetupForm(destination));
    }
}
