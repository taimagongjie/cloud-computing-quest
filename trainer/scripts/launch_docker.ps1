try { [Console]::OutputEncoding = [System.Text.Encoding]::UTF8 } catch {}
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
Clear-Host
Write-Host "Docker 实训窗口已就绪。" -ForegroundColor Cyan
Write-Host "把网页上的命令复制粘贴到这一行，按回车。" -ForegroundColor Yellow
Write-Host ""