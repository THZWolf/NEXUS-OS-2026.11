$ErrorActionPreference = 'Continue'
$repo = 'D:\submission.zip\NEXUS'
$work = Join-Path $env:TEMP 'opencode\nexus-recover'
Push-Location $repo
try {
    # pairs (sha, path) from snapshot index
    $pairs = @()
    foreach ($l in [IO.File]::ReadAllLines("$work\entries-raw.txt", [Text.Encoding]::UTF8)) {
        if ($l -match '^(\d{6}) ([0-9a-f]{40}) (\d)\t(.+)$' -and $Matches[3] -eq '0') {
            $pairs += ,@($Matches[2], $Matches[4])
        }
    }
    # only those reported missing
    $missing = @{}
    foreach ($m in [IO.File]::ReadAllLines("$work\missing-blobs.txt")) {
        if ($m -match '^[0-9a-f]{40}$') { $missing[$m.Trim()] = $true }
    }
    Write-Host ("missing to try: " + $missing.Count)

    $restored = 0; $nomatch = 0; $nofile = 0
    foreach ($p in $pairs) {
        $sha = $p[0]; $path = $p[1]
        if (-not $missing.ContainsKey($sha)) { continue }
        if (-not (Test-Path -LiteralPath $path)) { $nofile++; continue }
        if (Test-Path -LiteralPath $path -PathType Container) { $nofile++; continue }
        $h = (cmd /c "git hash-object -- `"$path`"" | Select-Object -Last 1)
        $useRaw = $false
        if ($h -ne $sha) {
            $h2 = (cmd /c "git hash-object --no-filters -- `"$path`"" | Select-Object -Last 1)
            if ($h2 -eq $sha) { $h = $h2; $useRaw = $true } else { $h = $null }
        }
        if ($h -eq $sha) {
            if ($useRaw) { cmd /c "git hash-object -w --no-filters -- `"$path`"" | Out-Null }
            else { cmd /c "git hash-object -w -- `"$path`"" | Out-Null }
            if ($LASTEXITCODE -eq 0) { $restored++ } else { Write-Host "write failed: $path" }
        } else {
            $nomatch++
            $hs = if ($h) { $h.Substring(0,8) } else { '?' }
            Write-Host ("NOMATCH {0}  file={1}  filtered={2}" -f $sha.Substring(0,8), $path, $hs)
        }
    }
    Write-Host "restored: $restored   nomatch: $nomatch   nofile: $nofile"
}
finally { Pop-Location }
