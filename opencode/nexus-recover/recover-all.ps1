$ErrorActionPreference = 'Continue'
$repo = 'D:\submission.zip\NEXUS'
$work = Join-Path $env:TEMP 'opencode\nexus-recover'
$tmp = Join-Path $work 'extract.tmp'
Add-Type -AssemblyName System.IO.Compression.FileSystem
$inner = 'D:\submission.zip\NEXUS\NEXUS (BETA TESTE V1)-20261114T221224Z-1-001.zip'
$outer = 'D:\submission.zip.zip'
Push-Location $repo
try {
    # 1) fresh missing list
    $shas = @()
    foreach ($l in [IO.File]::ReadAllLines("$work\entries-raw.txt", [Text.Encoding]::UTF8)) {
        if ($l -match '^(\d{6}) ([0-9a-f]{40}) (\d)\t' -and $Matches[3] -eq '0') { $shas += $Matches[2] }
    }
    $shas | Set-Content "$work\shas2.txt" -Encoding ASCII
    cmd /c "git cat-file --batch-check=`"%(objectname) %(objecttype)`" < `"$work\shas2.txt`" > `"$work\batch2.txt`""
    $missing = [ordered]@{}
    $lines = [IO.File]::ReadAllLines("$work\batch2.txt")
    for ($i = 0; $i -lt $lines.Count; $i++) {
        if ($lines[$i] -match 'missing$') { $missing[$shas[$i]] = $true }
    }
    Write-Host ("missing now: " + $missing.Count)

    # sha -> paths map
    $shaPaths = @{}
    foreach ($l in [IO.File]::ReadAllLines("$work\entries-raw.txt", [Text.Encoding]::UTF8)) {
        if ($l -match '^(\d{6}) ([0-9a-f]{40}) (\d)\t(.+)$' -and $Matches[3] -eq '0') {
            $s = $Matches[2]; $p = $Matches[4]
            if (-not $shaPaths.ContainsKey($s)) { $shaPaths[$s] = New-Object System.Collections.Generic.List[string] }
            $shaPaths[$s].Add($p)
        }
    }

    # 2) zip name lists
    function Get-ZipNames($z) {
        $zip = [IO.Compression.ZipFile]::OpenRead($z)
        try { return @($zip.Entries | ForEach-Object { $_.FullName }) } finally { $zip.Dispose() }
    }
    $zipInfo = @(
        @{ path = $inner; names = (Get-ZipNames $inner) },
        @{ path = $outer; names = (Get-ZipNames $outer) }
    )
    Write-Host ("zip names loaded: " + ($zipInfo | ForEach-Object { $_.names.Count }) -join ', ')

    function Test-AndWrite($sha, $file, $targetPath) {
        # returns $true if blob written
        $h = (cmd /c "git hash-object --path=`"$targetPath`" -- `"$file`"" | Select-Object -Last 1)
        if ($h -eq $sha) { cmd /c "git hash-object -w --path=`"$targetPath`" -- `"$file`"" | Out-Null; return ($LASTEXITCODE -eq 0) }
        $h2 = (cmd /c "git hash-object --no-filters -- `"$file`"" | Select-Object -Last 1)
        if ($h2 -eq $sha) { cmd /c "git hash-object -w --no-filters -- `"$file`"" | Out-Null; return ($LASTEXITCODE -eq 0) }
        return $false
    }

    $restored = 0; $still = @()
    foreach ($sha in @($missing.Keys)) {
        $paths = $shaPaths[$sha]
        if (-not $paths) { $still += "$sha (no path)"; continue }
        $done = $false
        foreach ($path in $paths) {
            if ($done) { break }
            # a) worktree
            if ((Test-Path -LiteralPath $path -PathType Leaf)) {
                if (Test-AndWrite $sha $path $path) { $done = $true; $restored++; Write-Host "RESTORED(worktree) $sha $path"; break }
            }
            # b) BETA folder copy
            $beta = Join-Path 'D:\submission.zip\NEXUS\NEXUS--BETA-TESTE-V1-' ($path -replace '/', '\')
            if (Test-Path -LiteralPath $beta -PathType Leaf) {
                if (Test-AndWrite $sha $beta $path) { $done = $true; $restored++; Write-Host "RESTORED(beta) $sha $path"; break }
            }
            # c) zip entries with suffix match
            $norm = $path -replace '\\', '/'
            foreach ($zi in $zipInfo) {
                if ($done) { break }
                foreach ($n in $zi.names) {
                    $nn = $n -replace '\\', '/'
                    if ($nn -eq $norm -or $nn.EndsWith('/' + $norm)) {
                        $zip = [IO.Compression.ZipFile]::OpenRead($zi.path)
                        try {
                            $e = $zip.Entries | Where-Object { ($_.FullName -replace '\\','/') -eq $nn } | Select-Object -First 1
                            if ($e) {
                                if (Test-Path $tmp) { Remove-Item $tmp -Force }
                                [IO.Compression.ZipFileExtensions]::ExtractToFile($e, $tmp, $true)
                                if (Test-AndWrite $sha $tmp $path) { $done = $true; $restored++; Write-Host "RESTORED(zip:$(Split-Path $zi.path -Leaf)) $sha $path" }
                            }
                        } finally { $zip.Dispose() }
                        if ($done) { break }
                    }
                }
            }
        }
        if (-not $done) { foreach ($p in $paths) { $still += "$sha $p" } }
    }
    Write-Host "`nRESTORED: $restored"
    Write-Host ("STILL MISSING: " + $still.Count)
    $still | ForEach-Object { Write-Host "  $_" }
    [IO.File]::WriteAllLines("$work\still-missing.txt", $still, (New-Object Text.UTF8Encoding($false)))
}
finally { Pop-Location }
