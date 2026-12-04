$ErrorActionPreference = 'Stop'
$root = 'D:\submission.zip\NEXUS'
$orig = 'C:\Users\Salles\AppData\Local\Temp\opencode\nexus-refactor-ps1\Build-Setup.original.ps1'
$lines = [System.IO.File]::ReadAllLines($orig)
"lines count: $($lines.Count)"
"line3: [$($lines[2])]"
function Get-Block([int]$from, [int]$to) { ($lines[($from - 1)..($to - 1)] -join [Environment]::NewLine) }
$blk = Get-Block 3 8
"block type: $($blk.GetType().Name)"
"block repr: [$blk]"
$projectRoot = $root
"projectRoot: [$projectRoot]"
"PSScriptRoot: [$PSScriptRoot]"
try { Invoke-Expression $blk } catch { "caught: $($_.Exception.Message)" }
"after: desktopProject=[$desktopProject]"