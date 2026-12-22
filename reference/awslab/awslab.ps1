# awslab.ps1 —— 本地 AWS 练习场控制台
# 用法：.\awslab.ps1 start|stop|status|reset|shell
param(
    [ValidateSet('start', 'stop', 'status', 'reset', 'shell')]
    [string]$Action = 'status'
)

$root  = Split-Path -Parent $MyInvocation.MyCommand.Path
$py    = Join-Path $root '.venv\Scripts\python.exe'
$awsExe = 'C:\Users\<用户名>\AppData\Local\Programs\Amazon\AWSCLIV2\aws.exe'
$port  = 5000
$ep    = "http://127.0.0.1:$port"

function Test-Lab {
    [bool](Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue)
}

function Start-Lab {
    if (Test-Lab) { return $true }
    if (-not (Test-Path $py)) { Write-Host "找不到 $py，venv 被删了？" -ForegroundColor Red; return $false }
    Start-Process -FilePath $py -ArgumentList '-m', 'moto.server', '-H', '127.0.0.1', '-p', "$port" -WindowStyle Hidden
    for ($i = 0; $i -lt 30; $i++) {
        Start-Sleep -Milliseconds 500
        if (Test-Lab) { return $true }
    }
    return $false
}

function Stop-Lab {
    $c = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue
    if ($c) {
        $c | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force -ErrorAction SilentlyContinue }
        Start-Sleep -Seconds 1
    }
}

function Show-Status {
    $on = Test-Lab
    Write-Host ""
    Write-Host "  本地 AWS 练习场：$(if($on){'运行中'}else{'已停止'})" -ForegroundColor $(if($on){'Green'}else{'DarkGray'})
    Write-Host "  接入点：$ep    档案：lab"
    if ($on) {
        $env:AWS_PROFILE = 'lab'; $env:AWS_DEFAULT_REGION = 'us-east-1'
        $v = & $awsExe --endpoint-url $ep --profile lab ec2 describe-vpcs --query 'length(Vpcs)' --output text 2>$null
        $s = & $awsExe --endpoint-url $ep --profile lab ec2 describe-subnets --query 'length(Subnets)' --output text 2>$null
        $i = & $awsExe --endpoint-url $ep --profile lab ec2 describe-instances --query 'length(Reservations[].Instances[])' --output text 2>$null
        $b = & $awsExe --endpoint-url $ep --profile lab s3 ls 2>$null
        Write-Host "  当前资源：VPC $v 个 / 子网 $s 个 / 实例 $i 台 / S3 桶 $((@($b) | Where-Object {$_}).Count) 个"
    }
    Write-Host ""
}

function Enter-Shell {
    if (-not (Start-Lab)) { Write-Host "启动失败" -ForegroundColor Red; Read-Host "回车退出"; return }
    $env:AWS_PROFILE = 'lab'
    $env:AWS_DEFAULT_REGION = 'us-east-1'
    $env:AWS_PAGER = ''

    # 本会话内 aws 自动打到练习场；aws-real 留给将来的真 AWS
    function global:aws { & $awsExe --endpoint-url $ep --profile lab @args }
    function global:aws-real { & $awsExe @args }

    Clear-Host
    Write-Host @"
==========================================================
        AWS 练习场 · 已就绪（本地模拟，不花钱，不联网）
==========================================================
  直接敲 aws 命令即可，例如：
      aws ec2 describe-vpcs
      aws ec2 create-vpc --cidr-block 10.10.0.0/16
      aws s3 ls
  查任务：notepad "$root\任务书-01-VPC基础.md"
  判分  ：powershell -File "$root\评分-01-VPC基础.ps1"
  重开一张干净桌面：退出后运行 .\awslab.ps1 reset
==========================================================
"@ -ForegroundColor Cyan
}

switch ($Action) {
    'start'  { if (Start-Lab) { Write-Host "练习场已启动：$ep" -ForegroundColor Green } else { Write-Host "启动失败" -ForegroundColor Red } }
    'stop'   { Stop-Lab; Write-Host "已停止" -ForegroundColor Yellow }
    'reset'  { Stop-Lab; Start-Sleep -Seconds 1; if (Start-Lab) { Write-Host "已重置为干净环境" -ForegroundColor Green } }
    'status' { Show-Status }
    'shell'  { Enter-Shell }
}
