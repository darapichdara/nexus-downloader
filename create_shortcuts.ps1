param([string]$AppDir)

$w      = New-Object -ComObject WScript.Shell
$target = Join-Path $AppDir "venv\Scripts\pythonw.exe"
$script = Join-Path $AppDir "nexus_downloader.py"
$icon   = Join-Path $AppDir "nexus.ico"

$places = @(
    [Environment]::GetFolderPath("Desktop"),
    [Environment]::GetFolderPath("Programs")
)

foreach ($p in $places) {
    $lnk = $w.CreateShortcut((Join-Path $p "NEXUS DOWNLOADER.lnk"))
    $lnk.TargetPath       = $target
    $lnk.Arguments        = '"' + $script + '"'
    $lnk.WorkingDirectory = $AppDir
    $lnk.IconLocation     = "$icon,0"
    $lnk.Description      = "NEXUS DOWNLOADER"
    $lnk.Save()
    Write-Host "Shortcut created: $p"
}
