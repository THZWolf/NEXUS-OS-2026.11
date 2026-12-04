Get-PSDrive -PSProvider FileSystem | ForEach-Object {
    $free = [math]::Round($_.Free/1GB,2)
    $used = [math]::Round($_.Used/1GB,2)
    Write-Output ("{0}: Free={1}GB Used={2}GB" -f $_.Name, $free, $used)
}
