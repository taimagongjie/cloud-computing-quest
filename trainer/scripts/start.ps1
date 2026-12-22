param([switch]$NoBrowser,[switch]$SkipBuild)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$runtime=Join-Path $root 'runtime'
$logs=Join-Path $runtime 'logs'
New-Item -ItemType Directory -Force -Path $logs,(Join-Path $runtime 'data') | Out-Null
$awsPython='D:\Desktop\我的文件\01_云计算\云计算_备赛资料大全\awslab\.venv\Scripts\python.exe'
if(-not(Test-Path -LiteralPath $awsPython)){ $awsPython=(Get-Command python -ErrorAction SilentlyContinue).Source }
New-Item -ItemType Directory -Force -Path (Join-Path $runtime 'data') | Out-Null
Set-Content -LiteralPath (Join-Path $runtime 'data\moto_python.txt') -Value $awsPython -Encoding utf8

Write-Host '=== 1/5 启动独立 AWS API（moto / us-east-1）===' -ForegroundColor Cyan
if(-not(Get-NetTCPConnection -LocalPort 5001 -State Listen -ErrorAction SilentlyContinue)){
  $p=Start-Process -FilePath $awsPython -ArgumentList '-m','moto.server','-H','127.0.0.1','-p','5001' -WindowStyle Hidden -RedirectStandardOutput (Join-Path $logs 'moto.out.log') -RedirectStandardError (Join-Path $logs 'moto.err.log') -PassThru
  Set-Content -LiteralPath (Join-Path $runtime 'moto.pid') -Value $p.Id -Encoding ascii
}
$ready=$false
for($i=0;$i -lt 30;$i++){if(Get-NetTCPConnection -LocalPort 5001 -State Listen -ErrorAction SilentlyContinue){$ready=$true;break};Start-Sleep -Seconds 1}
if(-not $ready){throw 'AWS API 5001 未启动'}

Write-Host '=== 1b/5 启动 AWS API 守护（掉线自动拉起）===' -ForegroundColor Cyan
$ka=Join-Path $PSScriptRoot 'moto_keepalive.ps1'
if((Test-Path -LiteralPath $ka) -and -not (Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'moto_keepalive' })){
  $shell=(Get-Process -Id $PID).Path
  Start-Process -FilePath $shell -ArgumentList '-NoProfile','-WindowStyle','Hidden','-File',$ka,'-Python',$awsPython -WindowStyle Hidden
}

Write-Host '=== 2/5 构建 EC2 原生 Server 镜像 ===' -ForegroundColor Cyan
if(-not $SkipBuild){& docker build -t gameday-ec2:1.1 (Join-Path $root 'ec2'); if($LASTEXITCODE -ne 0){throw 'EC2 镜像构建失败'}; & docker build -t gameday-efs:1.0 (Join-Path $root 'efs'); if($LASTEXITCODE -ne 0){throw 'EFS 镜像构建失败'}}

Write-Host '=== 3/5 启动 RDS、Adminer、ALB ===' -ForegroundColor Cyan
& docker compose -f (Join-Path $root 'compose.yaml') up -d --wait --wait-timeout 240
if($LASTEXITCODE -ne 0){throw '基础容器启动失败'}

Write-Host '=== 4/5 初始化 AWS API 资源 ===' -ForegroundColor Cyan
& python (Join-Path $root 'engine\aws_seed.py')

Write-Host '=== 5/5 启动 GameDay 控制平台与 EC2 实例 ===' -ForegroundColor Cyan
$service='/mnt/d/Desktop/我的文件/01_云计算/AWS_GAMEDAY_US_EAST_1/engine/install_service.sh'
& wsl -d Ubuntu -u root -- bash -lc "dos2unix '$service' >/dev/null 2>&1; bash '$service'"
Start-Sleep -Seconds 4
Write-Host "`nAWS GameDay 已启动：http://127.0.0.1:8766" -ForegroundColor Green
Write-Host 'ALB：http://127.0.0.1:18085'
Write-Host 'Adminer：http://127.0.0.1:18091（gameday / GameDay@2026 / test）'
if(-not $NoBrowser){Start-Process 'http://127.0.0.1:8766'}
