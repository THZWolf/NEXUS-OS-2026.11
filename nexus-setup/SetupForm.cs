using System.Diagnostics;
using System.Security.Principal;
using System.Runtime.InteropServices;
using System.Buffers.Binary;
using System.IO.Compression;
using System.Windows.Forms;

namespace NexusSetup;

internal sealed class SetupForm : Form
{
    private readonly TextBox _destination = new() { Text = @"C:\NexusDesktopOS", Dock = DockStyle.Fill };
    private readonly ProgressBar _progress = new() { Dock = DockStyle.Fill, Minimum = 0, Maximum = 1000 };
    private readonly Label _status = new() { AutoSize = true, Text = "Pronto para instalar o app NexusDesktopOS no Windows." };
    private readonly Button _install = new() { Text = "Instalar NexusDesktopOS", AutoSize = true };
    private readonly CheckBox _desktop = new() { Text = "Criar atalho na área de trabalho", Checked = true, AutoSize = true };

    public SetupForm(string? destination = null)
    {
        if (!string.IsNullOrWhiteSpace(destination)) _destination.Text = destination;
        Text = "NexusDesktopOS · Instalador";
        Size = new Size(650, 340);
        MinimumSize = new Size(560, 300);
        StartPosition = FormStartPosition.CenterScreen;
        FormBorderStyle = FormBorderStyle.FixedDialog;
        MaximizeBox = false;
        var root = new TableLayoutPanel { Dock = DockStyle.Fill, Padding = new Padding(22), ColumnCount = 1, RowCount = 7 };
        root.RowStyles.Add(new RowStyle(SizeType.AutoSize)); root.RowStyles.Add(new RowStyle(SizeType.AutoSize));
        root.RowStyles.Add(new RowStyle(SizeType.AutoSize)); root.RowStyles.Add(new RowStyle(SizeType.AutoSize));
        root.RowStyles.Add(new RowStyle(SizeType.AutoSize)); root.RowStyles.Add(new RowStyle(SizeType.Percent, 100));
        root.RowStyles.Add(new RowStyle(SizeType.AutoSize));
        Controls.Add(root);
        root.Controls.Add(new Label { Text = "NEXUS DESKTOPOS", Font = new Font("Segoe UI Semibold", 22), AutoSize = true, ForeColor = Color.FromArgb(16, 120, 95) });
        root.Controls.Add(new Label { Text = "Instala o Security Center, Workspace Nexus e módulos locais no Windows, sem VM ou Hyper-V.", AutoSize = true, Margin = new Padding(0, 4, 0, 18) });
        var pathRow = new TableLayoutPanel { Dock = DockStyle.Fill, ColumnCount = 2, AutoSize = true };
        pathRow.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100)); pathRow.ColumnStyles.Add(new ColumnStyle(SizeType.AutoSize));
        pathRow.Controls.Add(_destination, 0, 0);
        var browse = new Button { Text = "Procurar…", AutoSize = true };
        browse.Click += (_, _) => Browse(); pathRow.Controls.Add(browse, 1, 0);
        root.Controls.Add(new Label { Text = "Pasta de instalação", AutoSize = true }); root.Controls.Add(pathRow);
        root.Controls.Add(_desktop);
        var filler = new Panel { Dock = DockStyle.Fill }; root.Controls.Add(filler);
        var bottom = new TableLayoutPanel { Dock = DockStyle.Fill, ColumnCount = 2, RowCount = 2, AutoSize = true };
        bottom.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100)); bottom.ColumnStyles.Add(new ColumnStyle(SizeType.AutoSize));
        bottom.Controls.Add(_status, 0, 0); bottom.SetColumnSpan(_status, 2); bottom.Controls.Add(_progress, 0, 1); bottom.Controls.Add(_install, 1, 1);
        root.Controls.Add(bottom);
        _install.Click += async (_, _) => await InstallAsync();
    }

    private void Browse()
    {
        using var dialog = new FolderBrowserDialog { Description = "Escolha onde instalar o aplicativo NexusDesktopOS", SelectedPath = _destination.Text, ShowNewFolderButton = true };
        if (dialog.ShowDialog(this) == DialogResult.OK) _destination.Text = dialog.SelectedPath;
    }

    private async Task InstallAsync()
    {
        var destination = Path.GetFullPath(_destination.Text.Trim());
        var drive = Path.GetPathRoot(destination)?.TrimEnd(Path.DirectorySeparatorChar).ToUpperInvariant();
        if (drive is not ("C:" or "D:"))
        {
            MessageBox.Show(this, "Escolha uma pasta no disco C: ou D:.", "Destino inválido", MessageBoxButtons.OK, MessageBoxIcon.Warning);
            return;
        }
        if (!IsAdministrator())
        {
            var result = MessageBox.Show(this, "A instalação em Program Files precisa de permissão de administrador. Deseja reiniciar o setup como administrador?", "Permissão necessária", MessageBoxButtons.YesNo, MessageBoxIcon.Question);
            if (result == DialogResult.Yes) RelaunchElevated();
            return;
        }

        _install.Enabled = false;
        try
        {
            Directory.CreateDirectory(destination);
            _status.Text = "Instalando launcher…";
            var bundledLauncher = OpenBundledLauncher(Environment.Is64BitOperatingSystem);
            using (bundledLauncher.Stream)
            using (var output = new FileStream(Path.Combine(destination, "NexusDesktop.exe"), FileMode.Create, FileAccess.Write, FileShare.None))
                await CopyExactlyAsync(bundledLauncher.Stream, output, bundledLauncher.Length);

            _status.Text = "Instalando os módulos e runtimes locais…";
            var bundle = OpenBundledPayload("assets");
            var archivePath = Path.Combine(Path.GetTempPath(), "nexus-tools-" + Guid.NewGuid().ToString("N") + ".zip");
            try
            {
                using (bundle.Stream)
                using (var output = new FileStream(archivePath, FileMode.CreateNew, FileAccess.Write, FileShare.None, 1024 * 1024, useAsync: true))
                {
                    await CopyExactlyAsync(bundle.Stream, output, bundle.Length);
                }
                ZipFile.ExtractToDirectory(archivePath, destination, overwriteFiles: true);
                _progress.Value = 1000;
            }
            finally { try { File.Delete(archivePath); } catch { } }
            _status.Text = "Criando atalhos…";
            var launcherPath = Path.Combine(destination, "NexusDesktop.exe");
            var startMenu = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.CommonPrograms), "Nexus OS");
            Directory.CreateDirectory(startMenu);
            CreateShortcut(Path.Combine(startMenu, "Nexus Desktop.lnk"), launcherPath, "Abrir ferramentas Nexus no Windows");
            if (_desktop.Checked)
                CreateShortcut(Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.CommonDesktopDirectory), "Nexus Desktop.lnk"), launcherPath, "Abrir ferramentas Nexus no Windows");
            _status.Text = "Instalação concluída.";
            _progress.Value = 1000;
            if (MessageBox.Show(this, "NexusDesktopOS foi instalado. Deseja abrir o aplicativo agora?", "Instalação concluída", MessageBoxButtons.YesNo, MessageBoxIcon.Information) == DialogResult.Yes)
                Process.Start(new ProcessStartInfo(launcherPath) { UseShellExecute = true });
        }
        catch (Exception ex)
        {
            _status.Text = "Falha na instalação.";
            MessageBox.Show(this, ex.Message, "Erro de instalação", MessageBoxButtons.OK, MessageBoxIcon.Error);
        }
        finally { _install.Enabled = true; }
    }

    private static async Task CopyExactlyAsync(Stream source, Stream destination, long length)
    {
        var buffer = new byte[1024 * 1024];
        long copied = 0;
        while (copied < length)
        {
            var read = await source.ReadAsync(buffer.AsMemory(0, (int)Math.Min(buffer.Length, length - copied)));
            if (read == 0) throw new EndOfStreamException("O launcher integrado está incompleto.");
            await destination.WriteAsync(buffer.AsMemory(0, read));
            copied += read;
        }
    }

    private static (FileStream Stream, long Length) OpenBundledLauncher(bool x64) => OpenBundledPayload(x64 ? "x64" : "x86");

    private static (FileStream Stream, long Length) OpenBundledPayload(string payload)
    {
        const int FooterSize = 32;
        const string Signature = "NEXUSPKG";
        var path = Environment.ProcessPath ?? throw new InvalidOperationException("Não foi possível localizar o arquivo setup.");
        var stream = new FileStream(path, FileMode.Open, FileAccess.Read, FileShare.Read, 1024 * 1024, useAsync: true);
        try
        {
            if (stream.Length < FooterSize) throw new InvalidDataException("Os arquivos integrados não foram encontrados. Gere o pacote com Build-Setup.ps1.");
            stream.Position = stream.Length - FooterSize;
            Span<byte> footer = stackalloc byte[FooterSize];
            stream.ReadExactly(footer);
            var x86Length = checked((long)BinaryPrimitives.ReadUInt64LittleEndian(footer[..8]));
            var x64Length = checked((long)BinaryPrimitives.ReadUInt64LittleEndian(footer[8..16]));
            var assetsLength = checked((long)BinaryPrimitives.ReadUInt64LittleEndian(footer[16..24]));
            if (System.Text.Encoding.ASCII.GetString(footer[24..]) != Signature || x86Length <= 0 || x64Length <= 0 || assetsLength <= 0 || x86Length + x64Length + assetsLength > stream.Length - FooterSize)
                throw new InvalidDataException("O pacote setup está incompleto ou corrompido.");
            var length = payload switch { "x86" => x86Length, "x64" => x64Length, "assets" => assetsLength, _ => throw new ArgumentOutOfRangeException(nameof(payload)) };
            stream.Position = payload switch
            {
                "x86" => stream.Length - FooterSize - assetsLength - x64Length - x86Length,
                "x64" => stream.Length - FooterSize - assetsLength - x64Length,
                "assets" => stream.Length - FooterSize - assetsLength,
                _ => throw new ArgumentOutOfRangeException(nameof(payload))
            };
            return (stream, length);
        }
        catch { stream.Dispose(); throw; }
    }

    private static bool IsAdministrator() => new WindowsPrincipal(WindowsIdentity.GetCurrent()).IsInRole(WindowsBuiltInRole.Administrator);

    private void RelaunchElevated()
    {
        var start = new ProcessStartInfo(Environment.ProcessPath!) { UseShellExecute = true, Verb = "runas" };
        start.ArgumentList.Add("--destination");
        start.ArgumentList.Add(_destination.Text);
        Process.Start(start);
        Close();
    }

    private static void CreateShortcut(string path, string target, string description)
    {
        var shellType = Type.GetTypeFromProgID("WScript.Shell") ?? throw new InvalidOperationException("Windows Script Host indisponível.");
        dynamic shell = Activator.CreateInstance(shellType)!;
        dynamic shortcut = shell.CreateShortcut(path);
        shortcut.TargetPath = target;
        shortcut.WorkingDirectory = Path.GetDirectoryName(target);
        shortcut.Description = description;
        shortcut.IconLocation = target + ",0";
        shortcut.Save();
        Marshal.FinalReleaseComObject(shortcut);
        Marshal.FinalReleaseComObject(shell);
    }
}
