# 比赛模拟自动判分（从 Windows 运行）
# 用法：pwsh .\check.ps1
param(
    [string]$Key = 'D:\Desktop\_wsl_key2',
    [string]$Target = 'student@localhost',
    [int]$Port = 2222
)

$sshArgs = @('-p', $Port, '-i', $Key, '-o', 'BatchMode=yes', '-o', 'StrictHostKeyChecking=no', '-o', 'UserKnownHostsFile=NUL', $Target)
function Invoke-Remote([string]$cmd) { & ssh @sshArgs $cmd 2>$null }

$results = [ordered]@{}

# 1) SSH 可登录
$who = Invoke-Remote 'whoami'
$results['SSH 登录'] = ($who -eq 'student')

# 2) server 进程在运行
$proc = Invoke-Remote 'pgrep -f server.py >/dev/null && echo RUN || echo STOP'
$results['Server 进程运行'] = ($proc -eq 'RUN')

# 3) /health 返回 200
$code = Invoke-Remote 'curl -s -o /dev/null -w "%{http_code}" http://localhost:8080/health'
$results['健康检查 200'] = ($code -eq '200')

# 4) 数据库表存在
$db = Invoke-Remote 'python3 -c "import sqlite3;con=sqlite3.connect(''/home/student/app/test.db'');print(con.execute(''select count(*) from RdsKillsTest'').fetchone()[0])" 2>/dev/null'
$results['RDS 初始化(表存在)'] = ($null -ne $db -and $db -match '^\d+$')

# 5) 日志文件存在且有记录
$log = Invoke-Remote 'wc -l < /home/student/app/logs/server.log 2>/dev/null || echo 0'
$results['EFS 集中日志'] = ([int]($log.Trim()) -gt 0)

# 6) 配置端口正确
$port = Invoke-Remote 'grep -E "^port" /home/student/app/server.conf | tr -dc 0-9'
$results['配置文件端口'] = ($port -eq '8080')

# 7) 并发 30 出现 503（5 并发上限生效）
$codes = Invoke-Remote 'for i in $(seq 1 30); do curl -s -o /dev/null -w "%{http_code}\n" "http://localhost:8080/?id=c$i" & done; wait' 
$results['并发行为(200+503)'] = ($codes -join ',' -match '200' -and $codes -join ',' -match '503')

$score = 0
Write-Host "`n=== 比赛模拟判分 ===" -ForegroundColor Cyan
foreach ($k in $results.Keys) {
    $ok = $results[$k]
    if ($ok) { $score += 15; Write-Host ("{0,-22} {1}" -f $k, 'PASS') -ForegroundColor Green }
    else { Write-Host ("{0,-22} {1}" -f $k, 'FAIL') -ForegroundColor Red }
}
Write-Host ("得分：{0} / 105`n" -f $score) -ForegroundColor Yellow
