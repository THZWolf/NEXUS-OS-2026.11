using System.Diagnostics;
using System.Drawing;
using System.Security.Principal;
using System.Text;
using System.Windows.Forms;

namespace NexusCpuGpuLauncher;

internal sealed class LauncherForm : Form
{
    private readonly TextBox _isoPath = new() { ReadOnly = true, Dock = DockStyle.Fill };
    private readonly TextBox _vmName = new() { Text = "NexusOS-VM", Width = 190 };
    private readonly NumericUpDown _memory = new() { Minimum = 2048, Maximum = 65536, Increment = 1024, Value = 8192, Width = 120, ThousandsSeparator = true };
    private readonly NumericUpDown _cpus = new() { Minimum = 1, Maximum = 64, Value = Math.Clamp(Environment.ProcessorCount / 2, 1, 8), Width = 80 };
    private readonly NumericUpDown _disk = new() { Minimum = 32, Maximum = 1000, Value = 100, Increment = 10, Width = 100 };
    private readonly CheckBox _gpu = new() { Text = "Ativar GPU-P quando suportado pelo host", Checked = true, AutoSize = true };
    private readonly Label _status = new() { AutoSize = true, Text = "Selecione a ISO NexusOS-13.7.0-amd64.iso para criar a VM." };
    private readonly TextBox _log = new() { Multiline = true, ReadOnly = true, ScrollBars = ScrollBars.Vertical, Dock = DockStyle.Fill, BackColor = Color.FromArgb(16, 23, 32), ForeColor = Color.Gainsboro, Font = new Font("Consolas", 9) };
    private readonly Button _launch = new() { Text = "Criar / iniciar Nexus OS", AutoSize = true };

    public LauncherForm()
    {
        Text = "Nexus OS · CPU + GPU VM Launcher";
        MinimumSize = new Size(720, 560);
        Size = new Size(850, 650);
        StartPosition = FormStartPosition.CenterScreen;
        BackColor = Color.FromArgb(11, 17, 25);
        ForeColor = Color.FromArgb(232, 240, 242);
        Font = new Font("Segoe UI", 9);
        BuildUi();
        var bundledIso = Path.Combine(AppContext.BaseDirectory, "NexusOS-13.7.0-amd64.iso");
        if (File.Exists(bundledIso)) _isoPath.Text = bundledIso;
    }

    private void BuildUi()
    {
        var root = new TableLayoutPanel { Dock = DockStyle.Fill, Padding = new Padding(20), ColumnCount = 1, RowCount = 4 };
        root.RowStyles.Add(new RowStyle(SizeType.AutoSize));
        root.RowStyles.Add(new RowStyle(SizeType.AutoSize));
        root.RowStyles.Add(new RowStyle(SizeType.AutoSize));
        root.RowStyles.Add(new RowStyle(SizeType.Percent, 100));
        Controls.Add(root);
        root.Controls.Add(new Label { Text = "NEXUS OS · CPU + GPU", Font = new Font("Segoe UI Semibold", 20), AutoSize = true, ForeColor = Color.FromArgb(114, 224, 193), Margin = new Padding(0, 0, 0, 4) });
        root.Controls.Add(new Label { Text = "Launcher de VM Hyper-V personalizada · a janela do sistema convidado abre separada.", AutoSize = true, ForeColor = Color.LightGray, Margin = new Padding(0, 0, 0, 14) });

        var config = new TableLayoutPanel { Dock = DockStyle.Top, ColumnCount = 3, AutoSize = true, Padding = new Padding(12), BackColor = Color.FromArgb(17, 27, 38), Margin = new Padding(0, 0, 0, 10) };
        config.ColumnStyles.Add(new ColumnStyle(SizeType.AutoSize)); config.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100)); config.ColumnStyles.Add(new ColumnStyle(SizeType.AutoSize));
        AddRow(config, 0, "ISO Nexus OS", _isoPath, MakeButton("Selecionar…", SelectIso));
        AddRow(config, 1, "Nome da VM", _vmName, null);
        AddRow(config, 2, "Memória (MB)", _memory, null);
        AddRow(config, 3, "CPUs virtuais", _cpus, null);
        AddRow(config, 4, "Disco (GB)", _disk, null);
        config.Controls.Add(_gpu, 1, 5); config.SetColumnSpan(_gpu, 2);
        root.Controls.Add(config);

        var actions = new FlowLayoutPanel { Dock = DockStyle.Top, AutoSize = true, Padding = new Padding(0, 4, 0, 6) };
        _launch.Click += async (_, _) => await LaunchAsync();
        actions.Controls.Add(_launch);
        actions.Controls.Add(new Label { Text = "Requer Windows Pro/Enterprise/Education com Hyper-V habilitado. GPU-P é opcional e depende do driver e suporte do host; GPU física não é instalada no ISO.", AutoSize = true, MaximumSize = new Size(680, 0), ForeColor = Color.FromArgb(255, 189, 112), Margin = new Padding(8, 8, 0, 0) });
        root.Controls.Add(actions);
        var lower = new TableLayoutPanel { Dock = DockStyle.Fill, ColumnCount = 1, RowCount = 2 };
        lower.RowStyles.Add(new RowStyle(SizeType.AutoSize)); lower.RowStyles.Add(new RowStyle(SizeType.Percent, 100));
        lower.Controls.Add(_status, 0, 0); lower.Controls.Add(_log, 0, 1);
        root.Controls.Add(lower);
        Log("Pronto. Selecione a ISO incluída no projeto ou outra ISO Nexus OS.");
    }

    private static Button MakeButton(string text, EventHandler handler)
    {
        var button = new Button { Text = text, AutoSize = true, BackColor = Color.FromArgb(29, 53, 51), ForeColor = Color.FromArgb(190, 247, 223), FlatStyle = FlatStyle.Flat, Margin = new Padding(4) };
        button.Click += handler;
        return button;
    }

    private static void AddRow(TableLayoutPanel panel, int row, string label, Control control, Control? trailing)
    {
        panel.RowStyles.Add(new RowStyle(SizeType.AutoSize));
        panel.Controls.Add(new Label { Text = label, AutoSize = true, Anchor = AnchorStyles.Left, Margin = new Padding(4, 8, 12, 8), ForeColor = Color.LightGray }, 0, row);
        control.Margin = new Padding(4); panel.Controls.Add(control, 1, row);
        if (trailing is not null) panel.Controls.Add(trailing, 2, row);
    }

    private void SelectIso(object? sender, EventArgs e)
    {
        using var dialog = new OpenFileDialog { Filter = "ISO images (*.iso)|*.iso", Title = "Selecione a ISO Nexus OS" };
        if (dialog.ShowDialog(this) == DialogResult.OK) _isoPath.Text = dialog.FileName;
    }

    private async Task LaunchAsync()
    {
        var name = _vmName.Text.Trim();
        if (_isoPath.Text.Length == 0 || !File.Exists(_isoPath.Text)) { MessageBox.Show(this, "Selecione uma ISO válida do Nexus OS."); return; }
        if (!IsSafeName(name)) { MessageBox.Show(this, "Nome da VM inválido."); return; }
        SetBusy(true);
        try
        {
            var iso = Path.GetFullPath(_isoPath.Text);
            var vm = await RunPowerShellAsync(BuildScript(iso, name), requireElevation: true);
            Log(vm);
            _status.Text = "VM iniciada. Abrindo a janela Hyper-V…";
            await Task.Delay(1200);
            var connect = Process.Start(new ProcessStartInfo("vmconnect.exe") { UseShellExecute = true, ArgumentList = { Environment.MachineName, name } });
            if (connect is null) throw new InvalidOperationException("Não foi possível abrir o console da VM.");
            Log("Console do Nexus OS aberto em janela separada.");
        }
        catch (Exception ex)
        {
            _status.Text = "Não foi possível iniciar a VM.";
            Log("Falha: " + ex.Message);
            MessageBox.Show(this, ex.Message, "Falha ao iniciar Nexus OS", MessageBoxButtons.OK, MessageBoxIcon.Error);
        }
        finally { SetBusy(false); }
    }

    private string BuildScript(string iso, string name)
    {
        var vmRoot = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.CommonApplicationData), "NexusCpuGpuLauncher", "VMs", name);
        var vhd = Path.Combine(vmRoot, name + ".vhdx");
        var cpuCount = (int)_cpus.Value;
        var memory = checked((long)_memory.Value * 1024 * 1024);
        var disk = checked((long)_disk.Value * 1024 * 1024 * 1024);
        var gpu = _gpu.Checked ? "$gpuCmd=Get-Command Add-VMGpuPartitionAdapter -ErrorAction SilentlyContinue; if ($gpuCmd) { try { Add-VMGpuPartitionAdapter -VMName $name -ErrorAction Stop; Write-Output 'GPU-P habilitada.' } catch { Write-Output ('GPU-P indisponível: ' + $_.Exception.Message) } } else { Write-Output 'GPU-P não suportada por esta instalação do Hyper-V; usando adaptador de vídeo virtual padrão.' }" : "Write-Output 'GPU-P desativada; usando adaptador de vídeo virtual padrão.'";
        return $"$ErrorActionPreference='Stop'; Import-Module Hyper-V; $name='{Escape(name)}'; $iso='{Escape(iso)}'; $root='{Escape(vmRoot)}'; $vhd='{Escape(vhd)}'; if (-not (Get-VM -Name $name -ErrorAction SilentlyContinue)) {{ New-Item -ItemType Directory -Force -Path $root | Out-Null; New-VHD -Path $vhd -SizeBytes {disk} -Dynamic | Out-Null; try {{ New-VM -Name $name -Generation 2 -MemoryStartupBytes {memory} -VHDPath $vhd -Path $root | Out-Null; Set-VMProcessor -VMName $name -Count {cpuCount}; Set-VM -Name $name -AutomaticCheckpointsEnabled $true; Add-VMDvdDrive -VMName $name -Path $iso | Out-Null; Set-VMFirmware -VMName $name -EnableSecureBoot Off; {gpu} }} catch {{ Remove-VM -Name $name -Force -ErrorAction SilentlyContinue; Remove-Item -LiteralPath $vhd -Force -ErrorAction SilentlyContinue; throw }} }} else {{ $current=Get-VM -Name $name; if ($current.State -eq 'Running') {{ Write-Output 'VM já estava ligada.' }} else {{ Start-VM -Name $name | Out-Null; Write-Output 'VM existente iniciada.' }} }}; if ((Get-VM -Name $name).State -ne 'Running') {{ Start-VM -Name $name | Out-Null }}; Write-Output 'NEXUS_VM_RUNNING'";
    }

    private static async Task<string> RunPowerShellAsync(string script, bool requireElevation)
    {
        var encoded = Convert.ToBase64String(Encoding.Unicode.GetBytes(script));
        var start = new ProcessStartInfo("powershell.exe") { UseShellExecute = requireElevation, Verb = requireElevation ? "runas" : string.Empty, CreateNoWindow = !requireElevation };
        foreach (var arg in new[] { "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "RemoteSigned", "-EncodedCommand", encoded }) start.ArgumentList.Add(arg);
        if (!requireElevation) { start.RedirectStandardOutput = true; start.RedirectStandardError = true; }
        using var process = Process.Start(start) ?? throw new InvalidOperationException("Não foi possível iniciar PowerShell.");
        await process.WaitForExitAsync();
        if (process.ExitCode != 0) throw new InvalidOperationException("Hyper-V terminou com código " + process.ExitCode + ". Verifique se Hyper-V está instalado e habilitado.");
        return "Comando Hyper-V concluído.";
    }

    private static bool IsSafeName(string value) => value.Length is > 0 and <= 80 && value.All(c => char.IsLetterOrDigit(c) || c is ' ' or '-' or '_' or '.');
    private static string Escape(string value) => value.Replace("'", "''", StringComparison.Ordinal);
    private void SetBusy(bool busy) { UseWaitCursor = busy; _launch.Enabled = !busy; }
    private void Log(string message) => _log.AppendText($"[{DateTime.Now:HH:mm:ss}] {message}{Environment.NewLine}");
}
