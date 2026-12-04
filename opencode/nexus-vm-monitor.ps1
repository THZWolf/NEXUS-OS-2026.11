param()
# Talk HMP to the QEMU monitor via WSL2 localhost forwarding.
function Send-Qemu([string[]]$Commands) {
    $client = New-Object System.Net.Sockets.TcpClient
    $client.Connect('127.0.0.1', 4444)
    $stream = $client.GetStream()
    $stream.ReadTimeout = 3000
    $buf = New-Object byte[] 65536
    $output = ''
    # drain banner
    Start-Sleep -Milliseconds 300
    while ($stream.DataAvailable) { $n = $stream.Read($buf, 0, $buf.Length); $output += [Text.Encoding]::ASCII.GetString($buf, 0, $n) }
    foreach ($cmd in $Commands) {
        $bytes = [Text.Encoding]::ASCII.GetBytes("$cmd`n")
        $stream.Write($bytes, 0, $bytes.Length)
        Start-Sleep -Milliseconds 600
        while ($stream.DataAvailable) {
            $n = $stream.Read($buf, 0, $buf.Length)
            $output += [Text.Encoding]::ASCII.GetString($buf, 0, $n)
        }
    }
    $client.Close()
    return $output
}

$out = Send-Qemu @('info status', 'info cpus', 'info block', 'screendump /mnt/c/Users/Salles/AppData/Local/Temp/opencode/nexu-vm-shot.ppm')
$out
