$files = @(
  'D:\submission.zip\NEXUS\nexus-setup\BuildSetup.Common.ps1',
  'D:\submission.zip\NEXUS\nexus-setup\Build-Setup.ps1'
)
$bad = 0
foreach ($f in $files) {
  $tokens = $null; $errors = $null
  [System.Management.Automation.Language.Parser]::ParseFile($f, [ref]$tokens, [ref]$errors) | Out-Null
  if ($errors -and $errors.Count) {
    $bad++
    "PARSE ERRORS in ${f}:"
    $errors | ForEach-Object { "  line $($_.Extent.StartLineNumber): $($_.Message)" }
  } else {
    "PARSE OK  $([System.IO.Path]::GetFileName($f))"
  }
}
exit $bad