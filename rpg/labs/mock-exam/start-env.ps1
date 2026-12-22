# 一键启动本地一比一比赛环境（电脑重启后先跑这个）
# 用法：pwsh .\start-env.ps1
$ErrorActionPreference = 'Continue'

Write-Host '== 1) 启动 WSL 与 sshd ==' -ForegroundColor Cyan
wsl -d Ubuntu -u root -- bash -c "pgrep -x sshd >/dev/null || /usr/sbin/sshd"
wsl -d Ubuntu -u root -- bash -c "ss -lntp | grep -q ':2222' && echo 'SSH 已监听 localhost:2222' || echo '警告：2222 未监听'"

Write-Host '== 2) 检查模拟 Server ==' -ForegroundColor Cyan
wsl -d Ubuntu -u student -- bash -c "cd ~/app 2>/dev/null && (pgrep -f server.py >/dev/null && echo 'Server 运行中 (8080)' || echo 'Server 未运行：cd ~/app && nohup python3 server.py > run.out 2>&1 &') || echo '~/app 不存在：先按任务书部署'"

Write-Host '== 3) 检查本地 AWS 练习场 ==' -ForegroundColor Cyan
$awslab = 'D:\Desktop\我的文件\01_云计算\云计算_备赛资料大全\awslab'
if (Test-Path $awslab) {
    Push-Location $awslab
    $st = pwsh -NoProfile -File .\awslab.ps1 status 2>&1
    Pop-Location
    if ($st -match '运行中') { Write-Host 'AWS 练习场运行中 (127.0.0.1:5000)' }
    else {
        Write-Host 'AWS 练习场未运行，正在启动…'
        Push-Location $awslab; pwsh -NoProfile -File .\awslab.ps1 start; Pop-Location
    }
} else { Write-Host '未找到 awslab 目录' }

Write-Host ''
Write-Host '登录命令：' -ForegroundColor Yellow
Write-Host '  ssh -p 2222 -i D:\Desktop\_wsl_key2 student@localhost'
Write-Host '  或输入密码：student'
Write-Host '判分命令：pwsh .\check.ps1'
