using System.Windows.Forms;

namespace NexusDesktop.UI;

/// <summary>Toolbar of Nexus modules. Raises one event per module instead of exposing buttons.</summary>
internal sealed class ModuleToolbar : FlowLayoutPanel
{
    private readonly Button _securityCenter = CreateButton("Security Center");
    private readonly Button _dashboard = CreateButton("Workspace Nexus");
    private readonly Button _godseye = CreateButton("Godseye");
    private readonly Button _saturn = CreateButton("Saturn Benchmark");
    private readonly Button _jarvis = CreateButton("Configurar OpenJarvis");

    public ModuleToolbar()
    {
        Dock = DockStyle.Fill;
        AutoSize = true;
        WrapContents = true;
        BackColor = AppTheme.ToolbarBackground;
        Padding = new Padding(6);
        Margin = new Padding(0, 0, 0, 8);
        foreach (var button in new[] { _securityCenter, _dashboard, _godseye, _saturn, _jarvis }) Controls.Add(button);

        _securityCenter.Click += (_, _) => SecurityCenterRequested?.Invoke(this, EventArgs.Empty);
        _dashboard.Click += (_, _) => DashboardRequested?.Invoke(this, EventArgs.Empty);
        _godseye.Click += (_, _) => GodseyeRequested?.Invoke(this, EventArgs.Empty);
        _saturn.Click += (_, _) => SaturnRequested?.Invoke(this, EventArgs.Empty);
        _jarvis.Click += (_, _) => OpenJarvisRequested?.Invoke(this, EventArgs.Empty);
    }

    public event EventHandler? SecurityCenterRequested;
    public event EventHandler? DashboardRequested;
    public event EventHandler? GodseyeRequested;
    public event EventHandler? SaturnRequested;
    public event EventHandler? OpenJarvisRequested;

    private static Button CreateButton(string text) => new()
    {
        Text = text,
        AutoSize = true,
        FlatStyle = FlatStyle.Flat,
        BackColor = AppTheme.ButtonBackground,
        ForeColor = AppTheme.ButtonForeground,
        Margin = new Padding(5),
    };
}
