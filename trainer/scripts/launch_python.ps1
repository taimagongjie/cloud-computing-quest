try { [Console]::OutputEncoding = [System.Text.Encoding]::UTF8 } catch {}
$root = Split-Path -Parent $PSScriptRoot
Set-Location (Join-Path $root "python_lab")
Clear-Host
Write-Host "当前目录：$((Get-Location).Path)" -ForegroundColor Cyan
Write-Host ""
Write-Host "看目录：dir"
Write-Host "运行脚本：python 01_hello.py"
Write-Host "进入交互模式：python"
Write-Host ""