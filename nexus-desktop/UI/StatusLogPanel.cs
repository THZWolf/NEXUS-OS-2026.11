using System.ComponentModel;
using System.Windows.Forms;

namespace NexusDesktop.UI;

/// <summary>Status line plus timestamped activity log used at the bottom of the window.</summary>
internal sealed class StatusLogPanel : TableLayoutPanel
{
    private readonly Label _status = new()
    {
        Text = "Pronto · módulos integrados nesta janela",
        AutoSize = true,
        ForeColor = AppTheme.Accent,
    };

    private readonly TextBox _log = new()
    {
        Dock = DockStyle.Fill,
        Multiline = true,
        ReadOnly = true,
        ScrollBars = ScrollBars.Vertical,
        BackColor = AppTheme.LogBackground,
        ForeColor = AppTheme.LogForeground,
        BorderStyle = BorderStyle.None,
        Font = AppTheme.LogFont,
    };

    public StatusLogPanel()
    {
        Dock = DockStyle.Fill;
        RowCount = 2;
        ColumnCount = 1;
        Padding = new Padding(4, 5, 4, 0);
        RowStyles.Add(new RowStyle(SizeType.AutoSize));
        RowStyles.Add(new RowStyle(SizeType.Percent, 100));
        Controls.Add(_status);
        Controls.Add(_log);
    }

    [DesignerSerializationVisibility(DesignerSerializationVisibility.Hidden)]
    public string Status
    {
        get => _status.Text;
        set => _status.Text = value;
    }

    public void Write(string message) => _log.AppendText($"[{DateTime.Now:HH:mm:ss}] {message}{Environment.NewLine}");
}
