# closes ONLY the Studio window that has this one file open, then opens the new build.  reopen.ps1 [Practice.rbxl]
param([string]$Name = "Practice.rbxl")
$f = Join-Path (Split-Path $PSScriptRoot) $Name
Get-Process RobloxStudioBeta -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowTitle -like "*$Name*" } | Stop-Process -Force -Confirm:$false
Start-Sleep 2
$exe = (Get-ChildItem "$env:LOCALAPPDATA\Roblox\Versions" -Recurse -Filter RobloxStudioBeta.exe | Select-Object -First 1).FullName
Start-Process $exe -ArgumentList "`"$f`""
Start-Sleep 28
Get-Process RobloxStudioBeta | ForEach-Object { $_.MainWindowTitle }
