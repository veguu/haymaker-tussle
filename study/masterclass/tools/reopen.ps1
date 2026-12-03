# closes ONLY the Studio window that has Practice.rbxl open, then opens the new build
$f = Join-Path (Split-Path $PSScriptRoot) "Practice.rbxl"
Get-Process RobloxStudioBeta -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowTitle -like "*Practice.rbxl*" } | Stop-Process -Force -Confirm:$false
Start-Sleep 2
$exe = (Get-ChildItem "$env:LOCALAPPDATA\Roblox\Versions" -Recurse -Filter RobloxStudioBeta.exe | Select-Object -First 1).FullName
Start-Process $exe -ArgumentList "`"$f`""
Start-Sleep 28
Get-Process RobloxStudioBeta | ForEach-Object { $_.MainWindowTitle }
