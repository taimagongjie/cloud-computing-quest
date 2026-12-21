try { [Console]::OutputEncoding = [System.Text.Encoding]::UTF8 } catch {}
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
Clear-Host
Write-Host "正在连接 RDS 数据库，请稍等..." -ForegroundColor Cyan
Write-Host "出现 mysql> 提示符后，把网页上的 SQL 复制粘贴进来，按回车。" -ForegroundColor Yellow
Write-Host "想退出，输入 exit 再按回车。" -ForegroundColor DarkGray
Write-Host ""
$docker = (Get-Command docker -ErrorAction SilentlyContinue).Source
if (-not $docker) { $docker = "C:\Program Files\Docker\Docker\resources\bin\docker.exe" }
& $docker exec -it gameday-rds mysql -ugameday -pGameDay@2026 --default-character-set=utf8mb4 sql_lab
Write-Host ""
Write-Host "已退出 SQL 命令行。回到网页点“立即判分”。" -ForegroundColor Cyan
Read-Host "按回车键关闭窗口" | Out-Null