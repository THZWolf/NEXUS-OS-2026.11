using System.Diagnostics;
using System.Drawing;
using System.Globalization;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using System.Windows.Forms;

namespace KaliHyperVLauncher;

internal sealed class MainForm : Form
{
    private const string OfficialIsoName = "kali-linux-2026.2-installer-amd64.iso";
    // SHA256SUMS from cdimage.kali.org/kali-2026.2/, retrieved 2026-10-15.
    private const string OfficialSha256 = "6dbefacc95e3b556c19c48e8bae39b8b505e2d3a1aba0bfb7ab62b036c3d2ba3";
    private const string OfficialSumsUrl = "https://cdimage.kali.org/kali-2026.2/SHA256SUMS";
    private const string OfficialIsoUrl = "https://cdimage.kali.org/kali-2026.2/kali-linux-2026.2-installer-amd64.iso";
    private readonly TextBox _isoPath = new() { ReadOnly = true, Dock = DockStyle.Fill };
    private readonly TextBox _vmName = new() { Text = "Kali-2026-2", Width = 180 };
    private readonly NumericUpDown _memory = new() { Minimum = 4096, Maximum = 65536, Increment = 1024, Value = 8192, Width = 120, ThousandsSeparator = true };
    private readonly NumericUpDown _cpus = new() { Minimum = 2, Maximum = 32, Value = 4, Width = 80 };
    private readonly NumericUpDown _disk = new() { Minimum = 40, Maximum = 500, Value = 80, Increment = 10, Width = 100 };
    private readonly CheckBox _generation2 = new() { Text = "Generation 2 (UEFI, recomendado)", Checked = true, AutoSize = true };
    private readonly CheckBox _download = new() { Text = "Baixar ISO oficial (aprox. 4 GB)", AutoSize = true };
    private readonly Label _validation = new() { AutoSize = true, Text = "Selecione ou baixe o instalador oficial amd64 para validar." };
    private readonly Label _vmStatus = new() { AutoSize = true, Text = "Hyper-V: não consultado" };
    private readonly TextBox _log = new() { Multiline = true, ReadOnly = true, ScrollBars = ScrollBars.Vertical, Dock = DockStyle.Fill, BackColor = Color.FromArgb(16, 23, 32), ForeColor = Color.Gainsboro, Font = new Font("Consolas", 9) };
    private readonly Button _createButton = new() { Text = "Criar VM", AutoSize = true, Enabled = false };
    private readonly Button _startButton = new() { Text = "Iniciar VM", AutoSize = true, Enabled = false };
    private readonly Button _stopButton = new() { Text = "Desligar VM", AutoSize = true, Enabled = false };
    private readonly Button _connectButton = new() { Text = "Abrir console", AutoSize = true, Enabled = false };
    private readonly Button _refreshButton = new() { Text = "Atualizar estado", AutoSize = true };
    private string? _isoHash;

    public MainForm()
    {
        Text = "Kali Linux 2026.2 · Hyper-V Launcher x64";
        MinimumSize = new Size(760, 620);
        Size = new Size(920, 760);
        StartPosition = FormStartPosition.CenterScreen;
        BackColor = Color.FromArgb(11, 17, 25);
        ForeColor = Color.FromArgb(232, 240, 242);
        Font = new Font("Segoe UI", 9);
        BuildUi();
        Shown += async (_, _) => await RefreshVmStatusAsync();
    }

    private void BuildUi()
    {
        var root = new TableLayoutPanel { Dock = DockStyle.Fill, Padding = new Padding(20), ColumnCount = 1, RowCount = 5 };
        root.RowStyles.Add(new RowStyle(SizeType.AutoSize));
        root.RowStyles.Add(new RowStyle(SizeType.AutoSize));
        root.RowStyles.Add(new RowStyle(SizeType.AutoSize));
        root.RowStyles.Add(new RowStyle(SizeType.AutoSize));
        root.RowStyles.Add(new RowStyle(SizeType.Percent, 100));
        Controls.Add(root);

        var title = new Label { Text = "Kali Linux 2026.2 · Hyper-V", Font = new Font("Segoe UI Semibold", 20), AutoSize = true, ForeColor = Color.FromArgb(114, 224, 193), Margin = new Padding(0, 0, 0, 5) };
        root.Controls.Add(title);
        root.Controls.Add(new Label { Text = "Launcher x64 · valida o ISO oficial e prepara uma VM local. Não instala Kali no host.", AutoSize = true, ForeColor = Color.LightGray, Margin = new Padding(0, 0, 0, 16) });

        var config = new TableLayoutPanel { Dock = DockStyle.Top, ColumnCount = 3, AutoSize = true, Padding = new Padding(12), BackColor = Color.FromArgb(17, 27, 38), Margin = new Padding(0, 0, 0, 10) };
        config.ColumnStyles.Add(new ColumnStyle(SizeType.AutoSize)); config.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100)); config.ColumnStyles.Add(new ColumnStyle(SizeType.AutoSize));
        AddRow(config, 0, "ISO oficial", _isoPath, CreateButton("Selecionar…", SelectIso));
        AddRow(config, 1, "VM", _vmName, null);
        AddRow(config, 2, "Memória (MB)", _memory, null);
        AddRow(config, 3, "CPUs virtuais", _cpus, null);
        AddRow(config, 4, "Disco virtual (GB)", _disk, null);
        config.Controls.Add(_generation2, 1, 5); config.SetColumnSpan(_generation2, 2); config.Controls.Add(_download, 1, 6); config.SetColumnSpan(_download, 2);
        var downloadButton = CreateButton("Baixar ISO e validar", DownloadIso);
        config.Controls.Add(downloadButton, 2, 6);
        root.Controls.Add(config);

        var actionPanel = new FlowLayoutPanel { Dock = DockStyle.Top, AutoSize = true, FlowDirection = FlowDirection.LeftToRight, WrapContents = true, Padding = new Padding(0, 4, 0, 9) };
        _createButton.Click += async (_, _) => await CreateVmAsync();
        _startButton.Click += async (_, _) => await StartVmAsync();
        _stopButton.Click += async (_, _) => await StopVmAsync();
        _refreshButton.Click += async (_, _) => await RefreshVmStatusAsync();
        actionPanel.Controls.AddRange([_createButton, _startButton, _stopButton, _refreshButton]);
        root.Controls.Add(actionPanel);

        var statusPanel = new FlowLayoutPanel { Dock = DockStyle.Top, AutoSize = true, FlowDirection = FlowDirection.TopDown, Padding = new Padding(0, 0, 0, 10) };
        statusPanel.Controls.Add(_validation); statusPanel.Controls.Add(_vmStatus);
        var note = new Label { AutoSize = true, MaximumSize = new Size(840, 0), ForeColor = Color.FromArgb(255, 189, 112), Text = "Requer Windows 10/11 Pro, Enterprise ou Education com Hyper-V habilitado e permissões administrativas. A instalação dentro da VM é manual. Use apenas em ambientes autorizados." };
        statusPanel.Controls.Add(note);
        root.Controls.Add(statusPanel);
        root.Controls.Add(_log);
        Log("Pronto. SHA-256 esperado para o ISO installer-amd64 oficial: " + OfficialSha256);
        Log("Fonte do checksum: " + OfficialSumsUrl);
    }

    private static Button CreateButton(string text, EventHandler handler)
    {
        var button = new Button { Text = text, AutoSize = true, Margin = new Padding(5), BackColor = Color.FromArgb(29, 53, 51), ForeColor = Color.FromArgb(190, 247, 223), FlatStyle = FlatStyle.Flat };
        button.Click += handler;
        return button;
    }

    private static void AddRow(TableLayoutPanel panel, int row, string label, Control control, Control? trailing)
    {
        panel.RowStyles.Add(new RowStyle(SizeType.AutoSize));
        panel.Controls.Add(new Label { Text = label, AutoSize = true, Anchor = AnchorStyles.Left, Margin = new Padding(4, 8, 12, 8), ForeColor = Color.LightGray }, 0, row);
        control.Margin = new Padding(4, 4, 4, 4);
        panel.Controls.Add(control, 1, row);
        if (trailing is not null) panel.Controls.Add(trailing, 2, row);
    }

    private void SelectIso(object? sender, EventArgs e)
    {
        using var dialog = new OpenFileDialog { Filter = "ISO images (*.iso)|*.iso|All files (*.*)|*.*", Title = "Selecione o Kali Linux 2026.2 installer amd64" };
        if (dialog.ShowDialog(this) != DialogResult.OK) return;
        _isoPath.Text = dialog.FileName;
        _ = ValidateIsoAsync(dialog.FileName);
    }

    private async void DownloadIso(object? sender, EventArgs e)
    {
        if (!_download.Checked)
        {
            MessageBox.Show(this, "Marque a opção ‘Baixar ISO oficial’ para confirmar o download de aproximadamente 4 GB.", "Confirmação necessária", MessageBoxButtons.OK, MessageBoxIcon.Information);
            return;
        }
        using var dialog = new SaveFileDialog { FileName = OfficialIsoName, Filter = "ISO image (*.iso)|*.iso", Title = "Salvar ISO oficial Kali 2026.2 amd64" };
        if (dialog.ShowDialog(this) != DialogResult.OK) return;
        SetBusy(true);
        var partial = dialog.FileName + ".download";
        try
        {
            using var client = new HttpClient { Timeout = Timeout.InfiniteTimeSpan };
            client.DefaultRequestHeaders.UserAgent.ParseAdd("KaliHyperVLauncher/1.0");
            Log("Baixando imagem do domínio oficial cdimage.kali.org...");
            using var response = await client.GetAsync(OfficialIsoUrl, HttpCompletionOption.ResponseHeadersRead);
            response.EnsureSuccessStatusCode();
            await using (var source = await response.Content.ReadAsStreamAsync())
            await using (var destination = new FileStream(partial, FileMode.Create, FileAccess.Write, FileShare.None, 1024 * 1024, useAsync: true))
                await source.CopyToAsync(destination);
            File.Move(partial, dialog.FileName, overwrite: true);
            _isoPath.Text = dialog.FileName;
            await ValidateIsoAsync(dialog.FileName);
        }
        catch (Exception ex)
        {
            TryDelete(partial);
            Log("Download falhou: " + ex.Message);
            MessageBox.Show(this, ex.Message, "Falha no download", MessageBoxButtons.OK, MessageBoxIcon.Error);
        }
        finally { SetBusy(false); }
    }

    private async Task ValidateIsoAsync(string path)
    {
        SetBusy(true);
        _createButton.Enabled = false;
        _validation.Text = "Calculando SHA-256…";
        try
        {
            var info = new FileInfo(path);
            if (!info.Exists || info.Length < 100 * 1024 * 1024) throw new InvalidDataException("O arquivo não parece uma ISO válida (menor que 100 MB).");
            await using var stream = new FileStream(path, FileMode.Open, FileAccess.Read, FileShare.Read, 1024 * 1024, useAsync: true);
            var actual = Convert.ToHexString(await SHA256.HashDataAsync(stream)).ToLowerInvariant();
            _isoHash = actual;
            var validHash = CryptographicOperations.FixedTimeEquals(Convert.FromHexString(actual), Convert.FromHexString(OfficialSha256));
            var rightName = string.Equals(Path.GetFileName(path), OfficialIsoName, StringComparison.OrdinalIgnoreCase);
            _validation.Text = validHash ? "SHA-256 oficial confirmado · Kali installer amd64 2026.2" : "SHA-256 divergente · imagem não validada";
            _validation.ForeColor = validHash ? Color.LightGreen : Color.Salmon;
            _createButton.Enabled = validHash;
            Log($"ISO {info.Length / (1024d * 1024 * 1024):F2} GiB · SHA-256 {actual}");
            if (!validHash)
                Log("Esperado " + OfficialSha256 + ". Confira o arquivo SHA256SUMS no domínio oficial antes de usar outra imagem.");
            else if (!rightName)
                Log("Hash oficial válido; o nome de arquivo difere do nome oficial.");
        }
        catch (Exception ex)
        {
            _isoHash = null; _validation.Text = "Falha ao validar: " + ex.Message; _validation.ForeColor = Color.Salmon; _createButton.Enabled = false; Log("Validação falhou: " + ex.Message);
        }
        finally { SetBusy(false); }
    }

    private async Task CreateVmAsync()
    {
        if (string.IsNullOrWhiteSpace(_isoPath.Text) || _isoHash is null || !CryptographicOperations.FixedTimeEquals(Convert.FromHexString(_isoHash), Convert.FromHexString(OfficialSha256)))
        {
            MessageBox.Show(this, "Selecione e valide a ISO oficial antes de criar a VM.", "ISO não validada", MessageBoxButtons.OK, MessageBoxIcon.Warning);
            return;
        }
        var name = _vmName.Text.Trim();
        if (!IsSafeVmName(name)) { MessageBox.Show(this, "Nome inválido. Use letras, números, espaço, ponto, hífen ou sublinhado."); return; }
        var basePath = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.CommonApplicationData), "KaliHyperVLauncher", "VMs", name);
        var vhdPath = Path.Combine(basePath, name + ".vhdx");
        var generation = _generation2.Checked ? 2 : 1;
        var memory = checked((long)_memory.Value * 1024 * 1024);
        var cpus = (int)_cpus.Value;
        var diskBytes = checked((long)_disk.Value * 1024 * 1024 * 1024);
        if (MessageBox.Show(this, $"Criar VM Hyper-V ‘{name}’ com geração {generation}, {_memory.Value} MB RAM, {cpus} CPUs e disco dinâmico de {_disk.Value} GB?\n\nO Windows pode solicitar elevação administrativa. A instalação do Kali será manual.", "Confirmar criação da VM", MessageBoxButtons.YesNo, MessageBoxIcon.Question) != DialogResult.Yes) return;
        SetBusy(true);
        try
        {
            Directory.CreateDirectory(basePath);
            var script = $"$ErrorActionPreference='Stop'; Import-Module Hyper-V; if (Get-VM -Name '{EscapePs(name)}' -ErrorAction SilentlyContinue) {{ throw 'Já existe uma VM com esse nome.' }}; New-VHD -Path '{EscapePs(vhdPath)}' -SizeBytes {diskBytes} -Dynamic | Out-Null; try {{ New-VM -Name '{EscapePs(name)}' -Generation {generation} -MemoryStartupBytes {memory} -VHDPath '{EscapePs(vhdPath)}' -Path '{EscapePs(basePath)}' | Out-Null; Set-VMProcessor -VMName '{EscapePs(name)}' -Count {cpus}; Set-VMDvdDrive -VMName '{EscapePs(name)}' -Path '{EscapePs(Path.GetFullPath(_isoPath.Text))}'; Set-VM -Name '{EscapePs(name)}' -AutomaticCheckpointsEnabled $true; Write-Output 'VM_CREATED' }} catch {{ Remove-VM -Name '{EscapePs(name)}' -Force -ErrorAction SilentlyContinue; Remove-Item -LiteralPath '{EscapePs(vhdPath)}' -Force -ErrorAction SilentlyContinue; throw }}";
            var result = await RunPowerShellAsync(script, requireElevation: true);
            Log(result);
            if (!result.Contains("VM_CREATED", StringComparison.Ordinal)) throw new InvalidOperationException("Hyper-V não confirmou a criação.");
            MessageBox.Show(this, "VM criada. Inicie-a para concluir a instalação Kali pelo instalador oficial.", "VM pronta", MessageBoxButtons.OK, MessageBoxIcon.Information);
            await RefreshVmStatusAsync();
        }
        catch (Exception ex) { Log("Criação falhou: " + ex.Message); MessageBox.Show(this, ex.Message, "Falha ao criar VM", MessageBoxButtons.OK, MessageBoxIcon.Error); }
        finally { SetBusy(false); }
    }

    private async Task StartVmAsync() => await RunVmActionAsync("Start-VM", "iniciar");
    private async Task StopVmAsync() => await RunVmActionAsync("Stop-VM -TurnOff", "desligar");

    private async Task RunVmActionAsync(string action, string verb)
    {
        var name = _vmName.Text.Trim();
        if (!IsSafeVmName(name)) return;
        if (MessageBox.Show(this, $"Deseja {verb} a VM ‘{name}’?", "Confirmar", MessageBoxButtons.YesNo, MessageBoxIcon.Question) != DialogResult.Yes) return;
        SetBusy(true);
        try
        {
            var output = await RunPowerShellAsync($"$ErrorActionPreference='Stop'; Import-Module Hyper-V; {action} -Name '{EscapePs(name)}' -ErrorAction Stop; Write-Output 'ACTION_OK'", requireElevation: true);
            Log(output);
            await RefreshVmStatusAsync();
        }
        catch (Exception ex) { Log("Ação falhou: " + ex.Message); MessageBox.Show(this, ex.Message, "Erro Hyper-V", MessageBoxButtons.OK, MessageBoxIcon.Error); }
        finally { SetBusy(false); }
    }

    private async Task RefreshVmStatusAsync()
    {
        var name = _vmName.Text.Trim();
        if (!IsSafeVmName(name)) { _vmStatus.Text = "Nome de VM inválido"; return; }
        try
        {
            var output = await RunPowerShellAsync($"$ErrorActionPreference='Stop'; Import-Module Hyper-V; $vm=Get-VM -Name '{EscapePs(name)}' -ErrorAction SilentlyContinue; if ($null -eq $vm) {{ Write-Output 'NOT_FOUND' }} else {{ Write-Output ([string]$vm.State) }}", requireElevation: false);
            var state = output.Trim().Split('\n', StringSplitOptions.RemoveEmptyEntries).LastOrDefault()?.Trim() ?? "desconhecido";
            _vmStatus.Text = state switch { "NOT_FOUND" => "VM não encontrada", "Running" => "VM em execução", "Off" => "VM desligada", "Saved" => "VM salva", _ => "Hyper-V: " + state };
            _startButton.Enabled = state is "Off" or "Saved";
            _stopButton.Enabled = state == "Running";
            Log("Estado Hyper-V: " + state);
        }
        catch (Exception ex)
        {
            _vmStatus.Text = "Hyper-V indisponível ou não habilitado";
            _startButton.Enabled = _stopButton.Enabled = false;
            Log("Consulta Hyper-V: " + ex.Message);
        }
    }

    private static async Task<string> RunPowerShellAsync(string script, bool requireElevation)
    {
        var encoded = Convert.ToBase64String(Encoding.Unicode.GetBytes(script));
        var start = new ProcessStartInfo("powershell.exe") { UseShellExecute = requireElevation, Verb = requireElevation ? "runas" : string.Empty, CreateNoWindow = !requireElevation };
        start.ArgumentList.Add("-NoProfile"); start.ArgumentList.Add("-NonInteractive"); start.ArgumentList.Add("-ExecutionPolicy"); start.ArgumentList.Add("RemoteSigned"); start.ArgumentList.Add("-EncodedCommand"); start.ArgumentList.Add(encoded);
        if (!requireElevation) { start.RedirectStandardOutput = true; start.RedirectStandardError = true; }
        using var process = Process.Start(start) ?? throw new InvalidOperationException("Não foi possível iniciar o PowerShell.");
        if (!requireElevation)
        {
            var stdout = await process.StandardOutput.ReadToEndAsync(); var stderr = await process.StandardError.ReadToEndAsync();
            await process.WaitForExitAsync();
            if (process.ExitCode != 0) throw new InvalidOperationException(string.IsNullOrWhiteSpace(stderr) ? stdout : stderr);
            return stdout;
        }
        await process.WaitForExitAsync();
        if (process.ExitCode != 0) throw new InvalidOperationException("PowerShell/Hyper-V terminou com código " + process.ExitCode + ". Confirme a elevação e o recurso Hyper-V.");
        return "PowerShell Hyper-V concluído.";
    }

    private static bool IsSafeVmName(string name) => name.Length is > 0 and <= 80 && name.All(c => char.IsLetterOrDigit(c) || c is ' ' or '-' or '_' or '.');
    private static string EscapePs(string value) => value.Replace("'", "''", StringComparison.Ordinal);

    private void SetBusy(bool busy)
    {
        if (InvokeRequired) { BeginInvoke(() => SetBusy(busy)); return; }
        UseWaitCursor = busy;
        _createButton.Enabled = !busy && _isoHash is not null;
    }

    private void Log(string message)
    {
        if (InvokeRequired) { BeginInvoke(() => Log(message)); return; }
        _log.AppendText($"[{DateTime.Now.ToString("HH:mm:ss", CultureInfo.InvariantCulture)}] {message}{Environment.NewLine}");
    }

    private static void TryDelete(string path) { try { if (File.Exists(path)) File.Delete(path); } catch { } }
}
