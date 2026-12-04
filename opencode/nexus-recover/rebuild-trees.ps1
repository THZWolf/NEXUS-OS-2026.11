$ErrorActionPreference = 'Continue'
$repo = 'D:\submission.zip\NEXUS'
$work = Join-Path $env:TEMP 'opencode\nexus-recover'
$enc = New-Object System.Text.UTF8Encoding($false)
Push-Location $repo
try {
    # dump entries from the snapshot index (matches HEAD state)
    $env:GIT_INDEX_FILE = Join-Path $work 'index.4'
    cmd /c "git ls-files -s > `"$work\entries-raw.txt`""
    Remove-Item Env:\GIT_INDEX_FILE -ErrorAction SilentlyContinue

    $entries = @()
    foreach ($l in [IO.File]::ReadAllLines("$work\entries-raw.txt", [Text.Encoding]::UTF8)) {
        if ($l -eq '') { continue }
        if ($l -match '^(\d{6}) ([0-9a-f]{40}) (\d)\t(.+)$') {
            $mode = $Matches[1]; $sha = $Matches[2]; $stage = $Matches[3]; $path = $Matches[4]
            if ($stage -ne '0') { continue }
            $di = $path.LastIndexOf('/')
            if ($di -lt 0) { $dir = ''; $name = $path } else { $dir = $path.Substring(0, $di); $name = $path.Substring($di + 1) }
            $type = if ($mode -eq '160000') { 'commit' } else { 'blob' }
            $entries += [pscustomobject]@{ mode = $mode; sha = $sha; type = $type; dir = $dir; name = $name }
        }
    }
    Write-Host ("entries parsed: " + $entries.Count)

    $dirs = New-Object 'System.Collections.Generic.HashSet[string]'
    [void]$dirs.Add('')
    foreach ($e in $entries) {
        $d = $e.dir
        while ($true) {
            [void]$dirs.Add($d)
            if ($d -eq '') { break }
            $i = $d.LastIndexOf('/')
            $d = if ($i -lt 0) { '' } else { $d.Substring(0, $i) }
        }
    }

    $byDir = @{}
    foreach ($e in $entries) {
        if (-not $byDir.ContainsKey($e.dir)) { $byDir[$e.dir] = New-Object System.Collections.Generic.List[object] }
        $byDir[$e.dir].Add($e)
    }

    # deepest-first; build raw tree bytes and write with hash-object --literally
    # (format-validated only, no link check - links to missing blobs are expected)
    $ordered = $dirs | Sort-Object -Property @{ Expression = { if ($_ -eq '') { 0 } else { ($_ -split '/').Count } }; Descending = $true }
    $treeHash = @{}
    $failed = @()
    $rawFile = Join-Path $work 'tree-raw.bin'
    $errFile = Join-Path $work 'hashobj-err.txt'

    foreach ($dir in $ordered) {
        $pairKeys = New-Object System.Collections.Generic.List[string]
        $pairLines = New-Object System.Collections.Generic.List[string]

        if ($byDir.ContainsKey($dir)) {
            foreach ($e in $byDir[$dir]) {
                $pairKeys.Add($e.name + $(if ($e.type -eq 'tree') { '/' } else { '' }))
                $pairLines.Add("$($e.mode) $($e.type) $($e.sha)`t$($e.name)")
            }
        }
        foreach ($sd in $dirs) {
            if ($sd -eq '' -or $sd -eq $dir) { continue }
            $i = $sd.LastIndexOf('/')
            $p = if ($i -lt 0) { '' } else { $sd.Substring(0, $i) }
            if ($p -ne $dir) { continue }
            $sdName = if ($i -lt 0) { $sd } else { $sd.Substring($i + 1) }
            if (-not $treeHash.ContainsKey($sd)) { continue }
            $pairKeys.Add($sdName + '/')
            $pairLines.Add("40000 tree $($treeHash[$sd])`t$sdName")
        }

        $keyArr = $pairKeys.ToArray()
        $lineArr = $pairLines.ToArray()
        [Array]::Sort($keyArr, $lineArr, [StringComparer]::Ordinal)

        $ms = New-Object IO.MemoryStream
        foreach ($line in $lineArr) {
            $tab = $line.IndexOf("`t")
            $left = $line.Substring(0, $tab).Split(' ')
            $nm = $line.Substring($tab + 1)
            $b = [Text.Encoding]::ASCII.GetBytes($left[0]); $ms.Write($b, 0, $b.Length)
            $ms.WriteByte(0x20)
            $b = [Text.Encoding]::UTF8.GetBytes($nm); $ms.Write($b, 0, $b.Length)
            $ms.WriteByte(0x00)
            $b = New-Object byte[] 20
            for ($k = 0; $k -lt 20; $k++) { $b[$k] = [Convert]::ToByte($left[2].Substring($k * 2, 2), 16) }
            $ms.Write($b, 0, 20)
        }
        [IO.File]::WriteAllBytes($rawFile, $ms.ToArray())
        $out = cmd /c "git hash-object -t tree -w --stdin --literally < `"$rawFile`" 2> `"$errFile`""
        $h = ($out | Select-Object -Last 1)
        if ($LASTEXITCODE -eq 0 -and $h -match '^[0-9a-f]{40}$') {
            $treeHash[$dir] = $h.Trim()
        } else {
            $failed += $dir
            Write-Host "FAILED '$dir': $(([IO.File]::ReadAllText($errFile)).Trim())"
        }
    }

    $expect = '1cd6df0b3b5e95a584aa22477307b6fa5cbcf39f'
    Write-Host ("root tree: " + $treeHash[''] + "  expect $expect  match=" + ($treeHash[''] -eq $expect))
    Write-Host ("kali tree: " + $treeHash['kali-hyperv-launcher'] + "  expect c7e9d23c1b87cd4ef45c940bd4ce6919f1d30a32  match=" + ($treeHash['kali-hyperv-launcher'] -eq 'c7e9d23c1b87cd4ef45c940bd4ce6919f1d30a32'))
    Write-Host ("iso/config: " + $treeHash['iso/config'] + "  expect 99f7f0acfec1d9e4062dcc0c3231a0fd5b1713fe  match=" + ($treeHash['iso/config'] -eq '99f7f0acfec1d9e4062dcc0c3231a0fd5b1713fe'))
    Write-Host ("iso: " + $treeHash['iso'] + "  expect 677a06f4be85b07470ad4a9d661315ff7219e753  match=" + ($treeHash['iso'] -eq '677a06f4be85b07470ad4a9d661315ff7219e753'))
    Write-Host ("failed dirs: " + $failed.Count)
    foreach ($f in $failed) { Write-Host "  - $f" }
}
finally { Pop-Location }
