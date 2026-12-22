# Lab 3 · 负载均衡与故障转移
# 用法：powershell -ExecutionPolicy Bypass -File .\scripts\lab3-failover.ps1

$ErrorActionPreference = 'SilentlyContinue'
$lb = 'http://127.0.0.1:18080/'

function Get-Backend {
    $h = curl.exe -s --max-time 5 $lb
    if ($h -match 'WEB 1') { return 'A' }
    elseif ($h -match 'WEB 2') { return 'B' }
    else { return '?' }
}

Write-Host "`n===== Lab 3 · 负载均衡 =====`n" -ForegroundColor Cyan

Write-Host "1) 连续请求 8 次，看是否轮询" -ForegroundColor Yellow
$seq = @()
1..8 | ForEach-Object {
    $b = Get-Backend
    $seq += $b
    Write-Host ("   第 {0} 次 -> 后端 {1}" -f $_, $b)
}
$seqStr = $seq -join ''

Write-Host "`n2) 停掉后端 A（模拟机器宕机）" -ForegroundColor Yellow
docker stop lc-web1 | Out-Null
Start-Sleep -Seconds 2

$seq2 = @()
1..5 | ForEach-Object {
    $b = Get-Backend
    $seq2 += $b
    Write-Host ("   第 {0} 次 -> 后端 {1}" -f $_, $b)
}
$seq2Str = $seq2 -join ''

Write-Host "`n3) 恢复后端 A" -ForegroundColor Yellow
docker start lc-web1 | Out-Null
Start-Sleep -Seconds 3
docker restart lc-nginx | Out-Null
Start-Sleep -Seconds 3
$after = (1..4 | ForEach-Object { Get-Backend }) -join ''

Write-Host "`n----- 验收 -----" -ForegroundColor Green
$pass = $true

if ($seqStr -match 'AB' -or $seqStr -match 'BA') {
    Write-Host "[OK] 轮询正常：$seqStr" -ForegroundColor Green
} else {
    Write-Host "[FAIL] 没有轮询：$seqStr（检查 upstream 里的 zone 是否还在）" -ForegroundColor Red
    $pass = $false
}

if ($seq2Str -notmatch 'A') {
    Write-Host "[OK] 故障转移正常：停掉 A 后只走 B（$seq2Str）" -ForegroundColor Green
} else {
    Write-Host "[FAIL] 停掉 A 后仍返回 A：$seq2Str" -ForegroundColor Red
    $pass = $false
}

Write-Host "   恢复后：$after"

if ($pass) {
    Write-Host @"

三个关键点：

1. max_fails + fail_timeout
   一台连续失败 2 次，就被摘掉 10 秒。这 10 秒内请求不再发给它。
   这和云上负载均衡器"健康检查摘除不健康实例"是同一个机制。

2. 为什么重启 nginx 才能恢复
   nginx 在启动时解析 upstream 里的域名并缓存 IP。
   后端容器重启后 IP 可能变了，nginx 还记着旧 IP，必须重启或 reload。

3. 这对应云上的什么
   Nginx        →  应用负载均衡器 ALB
   web1/web2    →  目标组里的实例
   max_fails    →  健康检查阈值
   停 web1      →  实例不健康被摘除
   伸缩组       →  发现少了实例，自动补一台（这里没有，自己想想怎么加）

加难度：在 nginx 里加一台"假的"后端指向不存在的 IP，观察它被摘除的过程。
"@ -ForegroundColor DarkGray
} else {
    Write-Host "`n有问题，先跑 .\scripts\verify.ps1 体检。" -ForegroundColor Yellow
}