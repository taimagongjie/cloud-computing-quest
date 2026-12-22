# 本地云实验台 · 一键体检
# 用法：powershell -ExecutionPolicy Bypass -File .\scripts\verify.ps1

$ErrorActionPreference = 'SilentlyContinue'
$ok = 0; $bad = 0

function Check-Port($name, $port, $path = '/') {
    $url = "http://127.0.0.1:$port$path"
    $sw = [System.Diagnostics.Stopwatch]::StartNew()
    $r = try { $resp = Invoke-WebRequest $url -TimeoutSec 5 -UseBasicParsing; $resp.StatusCode } catch { $null }
    $sw.Stop()
    if ($r) {
        Write-Host ("  [OK]   {0,-22} {1,-6} {2,5} ms" -f $name, $port, $sw.ElapsedMilliseconds) -ForegroundColor Green
        $script:ok++
    } else {
        Write-Host ("  [FAIL] {0,-22} {1,-6} 无响应" -f $name, $port) -ForegroundColor Red
        $script:bad++
    }
}

function Check-Tcp($name, $port) {
    $c = New-Object System.Net.Sockets.TcpClient
    try {
        $iar = $c.BeginConnect('127.0.0.1', $port, $null, $null)
        $done = $iar.AsyncWaitHandle.WaitOne(2000)
        if ($done -and $c.Connected) {
            Write-Host ("  [OK]   {0,-22} {1,-6} TCP 可连" -f $name, $port) -ForegroundColor Green
            $script:ok++
        } else { throw }
    } catch {
        Write-Host ("  [FAIL] {0,-22} {1,-6} 连不上" -f $name, $port) -ForegroundColor Red
        $script:bad++
    } finally { $c.Close() }
}

Write-Host ""
Write-Host "===== 本地云实验台体检 =====" -ForegroundColor Cyan
Write-Host ""

Write-Host "容器：" -ForegroundColor Yellow
$names = docker ps --format '{{.Names}}' 2>$null
$want = @('lc-localstack','lc-mysql','lc-redis','lc-prometheus','lc-grafana','lc-web1','lc-web2','lc-nginx')
foreach ($w in $want) {
    if ($names -contains $w) { Write-Host "  [OK]   $w" -ForegroundColor Green; $ok++ }
    else { Write-Host "  [MISS] $w 未运行" -ForegroundColor Red; $bad++ }
}

Write-Host ""
Write-Host "服务：" -ForegroundColor Yellow
$trainer = Join-Path $PSScriptRoot '..\console-trainer\index.html'
if (Test-Path $trainer) { Write-Host "  [OK]   控制台训练器              文件就位（双击桌面入口打开）" -ForegroundColor Green; $ok++ }
else { Write-Host "  [FAIL] 控制台训练器              console-trainer\index.html 不见了" -ForegroundColor Red; $bad++ }
Check-Port '负载均衡入口'   18080 '/'
Check-Port 'Grafana'        3001  '/login'
Check-Port 'Prometheus'     9090  '/-/healthy'
Check-Port 'LocalStack'     4566  '/_localstack/health'
Check-Tcp  '后端 A (web1)'  8081
Check-Tcp  '后端 B (web2)'  8083
Check-Tcp  'MySQL'          3306
Check-Tcp  'Redis'          6379

Write-Host ""
Write-Host "负载均衡轮询：" -ForegroundColor Yellow
$seq = @()
for ($i = 0; $i -lt 4; $i++) {
    $h = curl.exe -s --max-time 5 http://127.0.0.1:18080/ 2>$null
    if ($h -match 'WEB 1') { $seq += 'A' } elseif ($h -match 'WEB 2') { $seq += 'B' } else { $seq += '?' }
}
$seqStr = $seq -join ''
if ($seqStr -match 'AB' -or $seqStr -match 'BA') {
    Write-Host "  [OK]   轮询正常：$seqStr" -ForegroundColor Green; $ok++
} else {
    Write-Host "  [WARN] 轮询异常：$seqStr（可能是单后端或 zone 未配置）" -ForegroundColor Yellow; $bad++
}

Write-Host ""
Write-Host "S3 接口：" -ForegroundColor Yellow
$env:AWS_ACCESS_KEY_ID = 'test'; $env:AWS_SECRET_ACCESS_KEY = 'test'; $env:AWS_DEFAULT_REGION = 'us-east-1'
$b = aws --endpoint-url http://127.0.0.1:4566 s3 ls 2>$null
if ($LASTEXITCODE -eq 0) {
    Write-Host "  [OK]   可列出存储桶：" -ForegroundColor Green
    if ($b) { $b | ForEach-Object { Write-Host "         $_" } } else { Write-Host "         （还没有桶，跑 lab1 建一个）" }
    $ok++
} else {
    Write-Host "  [FAIL] aws cli 无法访问 LocalStack" -ForegroundColor Red; $bad++
}

Write-Host ""
Write-Host "-----------------------------"
$color = if ($bad -eq 0) { 'Green' } else { 'Yellow' }
Write-Host ("通过 {0} 项，异常 {1} 项" -f $ok, $bad) -ForegroundColor $color
if ($bad -eq 0) { Write-Host "环境可用，双击桌面的「【云计算备赛】从这里开始.html」开始练习。" -ForegroundColor Green }
else { Write-Host "有异常项。先跑 docker compose up -d，再看 README 的排查建议。" -ForegroundColor Yellow }
Write-Host ""