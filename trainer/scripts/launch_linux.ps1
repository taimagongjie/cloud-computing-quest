try { [Console]::OutputEncoding = [System.Text.Encoding]::UTF8 } catch {}
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
Clear-Host
Write-Host "正在进入 Linux 服务器，请稍等几秒..." -ForegroundColor Cyan
Write-Host "看到 root@ 开头的提示符后，把网页上的命令复制粘贴进来，按回车。" -ForegroundColor Yellow
Write-Host "想退出，输入 exit 再按回车。" -ForegroundColor DarkGray
Write-Host ""
$docker = (Get-Command docker -ErrorAction SilentlyContinue).Source
if (-not $docker) { $docker = "C:\Program Files\Docker\Docker\resources\bin\docker.exe" }
& $docker exec -it gameday-ec2-a1 bash
Write-Host ""
Write-Host "已离开 Linux 服务器。回到网页点“我做好了，检查”。" -ForegroundColor Cyan
Read-Host "按回车键关闭窗口" | Out-Null