# 评分-02-EC2入门.ps1
param(
    [string]$Endpoint = 'http://127.0.0.1:5000',
    [string]$Profile  = 'lab'
)

$awsExe = 'C:\Users\<用户名>\AppData\Local\Programs\Amazon\AWSCLIV2\aws.exe'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path

function Invoke-Aws {
    param([string[]]$ArgList)
    $all = $ArgList + @('--endpoint-url', $Endpoint, '--profile', $Profile, '--output', 'json')
    $out = & $awsExe @all 2>$null
    if (-not $out) { return $null }
    return ($out | Out-String | ConvertFrom-Json)
}
function TagOf($obj, $key) {
    if (-not $obj) { return $null }
    $t = $obj.Tags | Where-Object { $_.Key -eq $key }
    if ($t) { return $t.Value } else { return $null }
}
function Az($inst) { if ($inst -and $inst.Placement) { return $inst.Placement.AvailabilityZone } else { return $null } }

Write-Host "`n=== 正在收集资源 ===" -ForegroundColor DarkCyan

$vpc = (Invoke-Aws @('ec2', 'describe-vpcs')).Vpcs | Where-Object { (TagOf $_ 'Name') -eq 'app-vpc' } | Select-Object -First 1
$vpcId = if ($vpc) { $vpc.VpcId } else { $null }
$pub2 = (Invoke-Aws @('ec2', 'describe-subnets')).Subnets | Where-Object { (TagOf $_ 'Name') -eq 'app-public-2' } | Select-Object -First 1
$sg = (Invoke-Aws @('ec2', 'describe-security-groups')).SecurityGroups | Where-Object { $_.GroupName -eq 'app-sg-web' } | Select-Object -First 1
$keys = (Invoke-Aws @('ec2', 'describe-key-pairs')).KeyPairs
$insts = (Invoke-Aws @('ec2', 'describe-instances')).Reservations.Instances

$w1 = $insts | Where-Object { (TagOf $_ 'Name') -eq 'app-web-1' } | Select-Object -First 1
$w2 = $insts | Where-Object { (TagOf $_ 'Name') -eq 'app-web-2' } | Select-Object -First 1

$sgId = if ($sg) { $sg.GroupId } else { $null }
$w1Sg = if ($w1) { ($w1.SecurityGroups | Where-Object { $_.GroupId -eq $sgId }) } else { $null }
$udFile = Join-Path $root 'userdata-web.sh'
$udOk = (Test-Path $udFile) -and ((Get-Content $udFile -Raw) -match 'httpd')

$checks = @(
    @{ N = 1; P = 10; D = '密钥对 app-key 已创建'; Ok = { $keys -and ($keys.KeyName -contains 'app-key') } },
    @{ N = 2; P = 15; D = 'app-web-1 在 app-vpc 内'; Ok = { $w1 -and $vpcId -and $w1.VpcId -eq $vpcId } },
    @{ N = 3; P = 15; D = 'app-web-1 关联了 app-sg-web'; Ok = { $w1Sg } },
    @{ N = 4; P = 10; D = 'app-web-1 实例类型 t3.micro'; Ok = { $w1 -and $w1.InstanceType -eq 't3.micro' } },
    @{ N = 5; P = 10; D = 'app-web-1 使用密钥对 app-key 登录'; Ok = { $w1 -and $w1.KeyName -eq 'app-key' } },
    @{ N = 6; P = 20; D = 'app-web-2 在另一个公有子网、跨 AZ'; Ok = { $w2 -and $pub2 -and $w2.SubnetId -eq $pub2.SubnetId -and $w1 -and (Az $w1) -ne (Az $w2) } },
    @{ N = 7; P = 10; D = '两台实例都打了 Name 标签'; Ok = { $w1 -and $w2 -and (TagOf $w1 'Name') -eq 'app-web-1' -and (TagOf $w2 'Name') -eq 'app-web-2' } },
    @{ N = 8; P = 10; D = 'User-Data 脚本已备好（含 httpd）'; Ok = { $udOk } }
)

$total = 0; $got = 0
Write-Host ""
Write-Host ("{0,-4}{1,-42}{2,-6}{3}" -f '序号', '检查项', '分值', '结果')
Write-Host ('-' * 70)
foreach ($c in $checks) {
    $total += $c.P
    $pass = $false
    try { $pass = [bool](& $c.Ok) } catch { $pass = $false }
    if ($pass) { $got += $c.P }
    $color = if ($pass) { 'Green' } else { 'Red' }
    $mark = if ($pass) { 'PASS' } else { 'FAIL' }
    Write-Host ("{0,-4}{1,-42}{2,-6}{3}" -f $c.N, $c.D, $c.P, $mark) -ForegroundColor $color
}
Write-Host ('-' * 70)
$rate = [math]::Round($got / $total * 100)
Write-Host ("得分：{0} / {1}   （{2}%）" -f $got, $total, $rate) -ForegroundColor Cyan
if ($got -eq $total) { Write-Host "`n满分。重置后限时 25 分钟不看任务书再做一遍。" -ForegroundColor Green }
elseif ($got -ge 60) { Write-Host "`n及格，只补 FAIL 项。" -ForegroundColor Yellow }
else { Write-Host "`n先别急着看答案，逐条核对：标签、子网、安全组、密钥对。" -ForegroundColor Red }
Write-Host ""
