using System.Drawing;

namespace NexusDesktop;

/// <summary>Shared palette and fonts so window, toolbar, log and browser stay visually consistent.</summary>
internal static class AppTheme
{
    public static readonly Color Background = Color.FromArgb(11, 17, 25);
    public static readonly Color Foreground = Color.FromArgb(232, 240, 242);
    public static readonly Color Accent = Color.FromArgb(114, 224, 193);
    public static readonly Color MutedForeground = Color.LightGray;
    public static readonly Color ToolbarBackground = Color.FromArgb(17, 27, 38);
    public static readonly Color ButtonBackground = Color.FromArgb(29, 53, 51);
    public static readonly Color ButtonForeground = Color.FromArgb(190, 247, 223);
    public static readonly Color LogBackground = Color.FromArgb(8, 14, 21);
    public static readonly Color LogForeground = Color.Gainsboro;

    public static readonly Font BaseFont = new("Segoe UI", 10);
    public static readonly Font TitleFont = new("Segoe UI Semibold", 23);
    public static readonly Font LogFont = new("Consolas", 9);
}
