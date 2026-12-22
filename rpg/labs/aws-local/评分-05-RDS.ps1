# 评分-05-RDS.ps1
param(
    [string]$Endpoint = 'http://127.0.0.1:5000',
    [string]$Profile  = 'lab'
)

$awsExe = 'C:\Users\<用户名>\AppData\Local\Programs\Amazon\AWSCLIV2\aws.exe'

function Invoke-Aws {
    param([string[]]$ArgList)
    $all = $ArgList + @('--endpoint-url', $Endpoint, '--profile', $Profile, '--output', 'json')
    $out = & $awsExe @all 2>$null
    if (-not $out) { return $null }
    return ($out | Out-String | ConvertFrom-Json)
}
function TagVal($tags, $key) {
    if (-not $tags) { return $null }
    $t = $tags | Where-Object { $_.Key -eq $key }
    if ($t) { return $t.Value } else { return $null }
}

Write-Host "`n=== 正在收集 RDS 数据库实例 ===" -ForegroundColor DarkCyan

$dbList = (Invoke-Aws @('rds', 'describe-db-instances', '--db-instance-identifier', 'app-db')).DBInstances
$db = $dbList | Select-Object -First 1

$checks = @(
    @{ N = 1; P = 20; D = '实例 app-db 存在，引擎为 mysql'; Ok = { $db -and $db.Engine -eq 'mysql' } },
    @{ N = 2; P = 15; D = '实例规格 db.t3.micro'; Ok = { $db -and $db.DBInstanceClass -eq 'db.t3.micro' } },
    @{ N = 3; P = 15; D = '分配存储 20GB'; Ok = { $db -and [int]$db.AllocatedStorage -eq 20 } },
    @{ N = 4; P = 15; D = '主账号为 admin'; Ok = { $db -and $db.MasterUsername -eq 'admin' } },
    @{ N = 5; P = 15; D = '标签 Name=app-db'; Ok = { $db -and (TagVal $db.TagList 'Name') -eq 'app-db' } },
    @{ N = 6; P = 10; D = '标签 Env=lab'; Ok = { $db -and (TagVal $db.TagList 'Env') -eq 'lab' } },
    @{ N = 7; P = 10; D = '数据库端点已生成，端口 3306'; Ok = { $db -and $db.Endpoint.Port -eq 3306 } }
)

$total = 0; $got = 0
Write-Host ""
Write-Host ("{0,-4}{1,-44}{2,-6}{3}" -f '序号', '检查项', '分值', '结果')
Write-Host ('-' * 70)
foreach ($c in $checks) {
    $total += $c.P
    $pass = $false
    try { $pass = [bool](& $c.Ok) } catch { $pass = $false }
    if ($pass) { $got += $c.P }
    $color = if ($pass) { 'Green' } else { 'Red' }
    $mark = if ($pass) { 'PASS' } else { 'FAIL' }
    Write-Host ("{0,-4}{1,-44}{2,-6}{3}" -f $c.N, $c.D, $c.P, $mark) -ForegroundColor $color
}
Write-Host ('-' * 70)
$rate = [math]::Round($got / $total * 100)
Write-Host ("得分：{0} / {1}   （{2}%）" -f $got, $total, $rate) -ForegroundColor Cyan
if ($got -eq $total) { Write-Host "`n满分。重置后限时 20 分钟不看任务书再做一遍。" -ForegroundColor Green }
elseif ($got -ge 60) { Write-Host "`n及格，只补 FAIL 项。" -ForegroundColor Yellow }
else { Write-Host "`n先别急着看答案，逐条核对：引擎、规格、存储、主账号、标签、端口。" -ForegroundColor Red }
Write-Host ""
