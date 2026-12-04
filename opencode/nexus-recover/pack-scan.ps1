$ErrorActionPreference = 'Continue'
$repo = 'D:\submission.zip\NEXUS'
$work = Join-Path $env:TEMP 'opencode\nexus-recover'
$ext = Join-Path $work 'packs1013'
Add-Type -AssemblyName System.IO.Compression.FileSystem
if (-not (Test-Path $ext)) { New-Item -ItemType Directory -Path $ext | Out-Null }
foreach ($p in @('microsoft.netcore.app.runtime.win-x64','microsoft.windowsdesktop.app.runtime.win-x64')) {
    $nupkg = Join-Path $work "$p.10.0.13.nupkg"
    $dest = Join-Path $ext $p
    if (-not (Test-Path (Join-Path $dest 'runtimes'))) {
        New-Item -ItemType Directory -Path $dest -Force | Out-Null
        [IO.Compression.ZipFile]::ExtractToDirectory($nupkg, $dest)
    }
}
# index extracted files by basename
$byBase = @{}
Get-ChildItem $ext -Recurse -File | ForEach-Object {
    if (-not $byBase.ContainsKey($_.Name)) { $byBase[$_.Name] = New-Object System.Collections.Generic.List[string] }
    $byBase[$_.Name].Add($_.FullName)
}
Write-Host ("pack files indexed: " + (Get-ChildItem $ext -Recurse -File).Count)

Push-Location $repo
try {
    $still = @()
    foreach ($l in [IO.File]::ReadAllLines("$work\still-missing2.txt", [Text.Encoding]::UTF8)) {
        if ($l -match '^([0-9a-f]{40}) (.+)$') { $still += ,@($Matches[1], $Matches[2]) }
    }
    $restored = 0; $left = @()
    foreach ($m in $still) {
        $sha = $m[0]; $path = $m[1]
        $b = [IO.Path]::GetFileName($path)
        $done = $false
        if ($byBase.ContainsKey($b)) {
            foreach ($f in $byBase[$b]) {
                $h = (cmd /c "git hash-object --no-filters -- `"$f`"" | Select-Object -Last 1)
                if ($h -eq $sha) {
                    cmd /c "git hash-object -w --no-filters -- `"$f`"" | Out-Null
                    if ($LASTEXITCODE -eq 0) { $done = $true; $restored++; break }
                }
            }
        }
        if (-not $done) { $left += "$sha $path" }
    }
    Write-Host "RESTORED(packs 10.0.13): $restored"
    Write-Host ("STILL MISSING: " + $left.Count)
    $left | ForEach-Object { Write-Host "  $_" }
    [IO.File]::WriteAllLines("$work\still-missing3.txt", $left, (New-Object Text.UTF8Encoding($false)))
}
finally { Pop-Location }
