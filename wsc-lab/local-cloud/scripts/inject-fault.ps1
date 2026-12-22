# 故障注入器 · 只给你现象，答案在 answers.md
# 用法：
#   powershell -ExecutionPolicy Bypass -File .\scripts\inject-fault.ps1         随机注入一个故障
#   powershell -ExecutionPolicy Bypass -File .\scripts\inject-fault.ps1 -List   看有哪些故障
#   powershell -ExecutionPolicy Bypass -File .\scripts\inject-fault.ps1 -Fix    全部恢复

param(
    [switch]$List,
    [switch]$Fix,
    [int]$Id = 0
)

$ErrorActionPreference = 'SilentlyContinue'
$root = Split-Path $PSScriptRoot -Parent
$stateFile = Join-Path $root '.fault-state'

$faults = @(
    @{ Id = 1; Name = '后端 A 掉线';     Hint = '访问 18080 只能看到 B' },
    @{ Id = 2; Name = 'Nginx 上游端口写错'; Hint = '访问 18080 直接 502' },
    @{ Id = 3; Name = 'Redis 停止';      Hint = 'Redis 端口连不上' },
    @{ Id = 4; Name = 'MySQL 停止';      Hint = '数据库连接被拒绝' },
    @{ Id = 5; Name = 'Nginx 健康路径冲突'; Hint = '18080 访问变慢或超时' }
)

if ($List) {
    Write-Host "`n可注入的故障：`n" -ForegroundColor Cyan
    $faults | ForEach-Object { Write-Host ("  {0}. {1}  —— 现象：{2}" -f $_.Id, $_.Name, $_.Hint) }
    Write-Host ""
    exit
}

if ($Fix) {
    Write-Host "`n恢复所有故障..." -ForegroundColor Yellow
    Set-Location $root
    # 还原 nginx 配置
    $conf = Join-Path $root 'nginx\default.conf'
    (Get-Content $conf -Raw) -replace 'server web1:81','server web1:80' -replace 'server web2:81','server web2:80' -replace 'proxy_read_timeout 1s','proxy_read_timeout 5s' | Set-Content $conf -Encoding UTF8
    docker start lc-web1 lc-web2 lc-redis lc-mysql 2>&1 | Out-Null
    Start-Sleep -Seconds 2
    docker restart lc-nginx 2>&1 | Out-Null
    if (Test-Path $stateFile) { Remove-Item $stateFile -Force }
    Write-Host "已恢复。跑 .\scripts\verify.ps1 确认。" -ForegroundColor Green
    exit
}

if ($Id -eq 0) { $Id = Get-Random -Minimum 1 -Maximum 6 }
$f = $faults | Where-Object { $_.Id -eq $Id }

Write-Host "`n已注入故障 #$Id" -ForegroundColor Yellow
Write-Host "现在开始计时，15 分钟内定位并修复。`n" -ForegroundColor White

Set-Location $root
switch ($Id) {
    1 { docker stop lc-web1 | Out-Null }
    2 {
        $conf = Join-Path $root 'nginx\default.conf'
        (Get-Content $conf -Raw) -replace 'server web1:80','server web1:81' -replace 'server web2:80','server web2:81' | Set-Content $conf -Encoding UTF8
        docker restart lc-nginx | Out-Null
    }
    3 { docker stop lc-redis | Out-Null }
    4 { docker stop lc-mysql | Out-Null }
    5 {
        $conf = Join-Path $root 'nginx\default.conf'
        (Get-Content $conf -Raw) -replace 'proxy_read_timeout 5s','proxy_read_timeout 1s' -replace 'zone backend 64k;','' | Set-Content $conf -Encoding UTF8
        docker restart lc-nginx | Out-Null
    }
}

$Id | Out-File $stateFile -Encoding ascii
Start-Sleep -Seconds 2

Write-Host "当前现象：" -ForegroundColor Cyan
switch ($Id) {
    1 { $h = curl.exe -s --max-time 5 http://127.0.0.1:18080/; Write-Host "  18080 返回：$((($h -match 'WEB (\d)') | ForEach-Object { "后端 " + $Matches[1] }) -join '')" }
    2 { $c = curl.exe -s -o $null -w '%{http_code}' --max-time 6 http://127.0.0.1:18080/; Write-Host "  18080 状态码：$c" }
    3 { $t = Test-NetConnection 127.0.0.1 -Port 6379 -InformationLevel Quiet -WarningAction SilentlyContinue; Write-Host "  6379 可连：$t" }
    4 { $t = Test-NetConnection 127.0.0.1 -Port 3306 -InformationLevel Quiet -WarningAction SilentlyContinue; Write-Host "  3306 可连：$t" }
    5 { $sw = [System.Diagnostics.Stopwatch]::StartNew(); $c = curl.exe -s -o $null -w '%{http_code}' --max-time 8 http://127.0.0.1:18080/; $sw.Stop(); Write-Host "  18080 状态码：$c，耗时 $($sw.ElapsedMilliseconds) ms" }
}

Write-Host @"

现在只准做三件事：
  1. 看现象，写下你的第一反应（猜什么）
  2. 用命令验证你的猜测，而不是改配置试
  3. 找到原因后修复，然后对比答案

答题纸：scripts\fault-answers.md
恢复：  .\scripts\inject-fault.ps1 -Fix
"@ -ForegroundColor DarkGray