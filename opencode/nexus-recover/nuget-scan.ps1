$ErrorActionPreference = 'Continue'
$repo = 'D:\submission.zip\NEXUS'
$work = Join-Path $env:TEMP 'opencode\nexus-recover'
Push-Location $repo
try {
    # missing blobs (bin/ + obj/ only - the staged-deletion side)
    $missing = @{}
    foreach ($l in [IO.File]::ReadAllLines("$work\still-missing.txt", [Text.Encoding]::UTF8)) {
        if ($l -match '^([0-9a-f]{40}) (.+)$' -and ($Matches[2] -like 'kali-hyperv-launcher/*')) {
            $missing[$Matches[1]] = $Matches[2]
        }
    }
    Write-Host ("kali missing blobs: " + $missing.Count)

    # basename -> missing shas
    $byBase = @{}
    foreach ($kv in $missing.GetEnumerator()) {
        $b = [IO.Path]::GetFileName($kv.Value)
        if (-not $byBase.ContainsKey($b)) { $byBase[$b] = New-Object System.Collections.Generic.List[string] }
        $byBase[$b].Add($kv.Key)
    }

    # index nuget cache by basename (candidates only)
    $nugetRoot = Join-Path $env:USERPROFILE '.nuget\packages'
    $cand = @{}
    if (Test-Path $nugetRoot) {
        Get-ChildItem $nugetRoot -Recurse -File -ErrorAction SilentlyContinue | ForEach-Object {
            if ($byBase.ContainsKey($_.Name)) {
                if (-not $cand.ContainsKey($_.Name)) { $cand[$_.Name] = New-Object System.Collections.Generic.List[string] }
                $cand[$_.Name].Add($_.FullName)
            }
        }
    }
    Write-Host ("nuget candidate files: " + (($cand.Values | ForEach-Object { $_.Count }) | Measure-Object -Sum).Sum)

    $restored = 0; $still = @()
    foreach ($kv in $missing.GetEnumerator()) {
        $sha = $kv.Key; $path = $kv.Value
        $b = [IO.Path]::GetFileName($path)
        $done = $false
        if ($cand.ContainsKey($b)) {
            foreach ($f in $cand[$b]) {
                $h = (cmd /c "git hash-object --no-filters -- `"$f`"" | Select-Object -Last 1)
                if ($h -eq $sha) {
                    cmd /c "git hash-object -w --no-filters -- `"$f`"" | Out-Null
                    if ($LASTEXITCODE -eq 0) { $done = $true; $restored++; Write-Host "RESTORED(nuget) $sha $path"; break }
                }
            }
        }
        if (-not $done) { $still += "$sha $path" }
    }
    Write-Host "RESTORED(nuget): $restored"
    Write-Host ("STILL MISSING: " + $still.Count)
    $still | ForEach-Object { Write-Host "  $_" }
    [IO.File]::WriteAllLines("$work\still-missing2.txt", $still, (New-Object Text.UTF8Encoding($false)))
}
finally { Pop-Location }
