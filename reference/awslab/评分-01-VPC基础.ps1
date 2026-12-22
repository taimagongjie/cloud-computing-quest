# 评分-01-VPC基础.ps1 —— 自动判分（和赛场平台一个思路：按项给分，做对就有分）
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

function TagOf($obj, $key) {
    if (-not $obj) { return $null }
    $t = $obj.Tags | Where-Object { $_.Key -eq $key }
    if ($t) { return $t.Value } else { return $null }
}

Write-Host "`n=== 正在收集资源 ===" -ForegroundColor DarkCyan

$vpcList = (Invoke-Aws @('ec2', 'describe-vpcs')).Vpcs
$subnetList = (Invoke-Aws @('ec2', 'describe-subnets')).Subnets
$igwList = (Invoke-Aws @('ec2', 'describe-internet-gateways')).InternetGateways
$rtList = (Invoke-Aws @('ec2', 'describe-route-tables')).RouteTables
$sgList = (Invoke-Aws @('ec2', 'describe-security-groups')).SecurityGroups

$vpc   = $vpcList | Where-Object { (TagOf $_ 'Name') -eq 'app-vpc' } | Select-Object -First 1
$vpcId = if ($vpc) { $vpc.VpcId } else { $null }

function Find-Subnet($name) {
    if (-not $vpcId) { return $null }
    $subnetList | Where-Object { $_.VpcId -eq $vpcId -and (TagOf $_ 'Name') -eq $name } | Select-Object -First 1
}
$pub1  = Find-Subnet 'app-public-1'
$pub2  = Find-Subnet 'app-public-2'
$priv1 = Find-Subnet 'app-private-1'
$priv2 = Find-Subnet 'app-private-2'

$igw = $igwList | Where-Object { (TagOf $_ 'Name') -eq 'app-igw' } | Select-Object -First 1
$rt  = $rtList  | Where-Object { (TagOf $_ 'Name') -eq 'app-rt-public' -and $_.VpcId -eq $vpcId } | Select-Object -First 1
$sg  = $sgList  | Where-Object { $_.GroupName -eq 'app-sg-web' -and $_.VpcId -eq $vpcId } | Select-Object -First 1

# ---------- 判分项 ----------
$checks = @(
    @{ N = 1;  P = 15; D = 'VPC 10.10.0.0/16 存在且命名 app-vpc'; Ok = { $vpc -and $vpc.CidrBlock -eq '10.10.0.0/16' } },
    @{ N = 2;  P = 10; D = '公有子网 1 = 10.10.1.0/24';            Ok = { $pub1 -and $pub1.CidrBlock -eq '10.10.1.0/24' } },
    @{ N = 3;  P = 10; D = '公有子网 2 = 10.10.2.0/24';            Ok = { $pub2 -and $pub2.CidrBlock -eq '10.10.2.0/24' } },
    @{ N = 4;  P = 8;  D = '私有子网 1 = 10.10.11.0/24';           Ok = { $priv1 -and $priv1.CidrBlock -eq '10.10.11.0/24' } },
    @{ N = 5;  P = 8;  D = '私有子网 2 = 10.10.12.0/24';           Ok = { $priv2 -and $priv2.CidrBlock -eq '10.10.12.0/24' } },
    @{ N = 6;  P = 9;  D = '两个公有子网在不同可用区（真高可用）'; Ok = { $pub1 -and $pub2 -and $pub1.AvailabilityZone -ne $pub2.AvailabilityZone } },
    @{ N = 7;  P = 10; D = 'IGW app-igw 已附加到 VPC';             Ok = { $igw -and ($igw.Attachments | Where-Object { $_.VpcId -eq $vpcId -and $_.State -eq 'available' }) } },
    @{ N = 8;  P = 15; D = '公有路由表有 0.0.0.0/0 → app-igw';      Ok = { $rt -and $igw -and ($rt.Routes | Where-Object { $_.DestinationCidrBlock -eq '0.0.0.0/0' -and $_.GatewayId -eq $igw.InternetGatewayId }) } },
    @{ N = 9;  P = 10; D = '两个公有子网已关联该路由表';           Ok = { $rt -and $pub1 -and $pub2 -and ($rt.Associations.SubnetId -contains $pub1.SubnetId) -and ($rt.Associations.SubnetId -contains $pub2.SubnetId) } },
    @{ N = 10; P = 5;  D = '安全组 app-sg-web 放行 80 和 443';     Ok = {
            if (-not $sg) { return $false }
            $ports = ($sg.IpPermissions | Where-Object { $_.IpProtocol -eq 'tcp' }).FromPort
            return (($ports -contains 80) -and ($ports -contains 443))
        } }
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

if ($got -eq $total) {
    Write-Host "`n满分。现在重置环境，限时 20 分钟再做一遍，不看任务书。" -ForegroundColor Green
} elseif ($got -ge 60) {
    Write-Host "`n及格。只补 FAIL 的那几项，别全重做。" -ForegroundColor Yellow
} else {
    Write-Host "`n先别看答案。按 FAIL 项逐条查：名字对不对？ID 接住没有？关联做了没有？" -ForegroundColor Red
}
Write-Host ""
