# 评分-04-ELB与ASG.ps1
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

Write-Host "`n=== 正在收集负载均衡与扩缩容资源 ===" -ForegroundColor DarkCyan

# 基础网络 ID
$vpcId  = (Invoke-Aws @('ec2', 'describe-vpcs', '--filters', 'Name=tag:Name,Values=app-vpc')).Vpcs[0].VpcId
$pub1   = (Invoke-Aws @('ec2', 'describe-subnets', '--filters', 'Name=tag:Name,Values=app-public-1')).Subnets[0].SubnetId
$pub2   = (Invoke-Aws @('ec2', 'describe-subnets', '--filters', 'Name=tag:Name,Values=app-public-2')).Subnets[0].SubnetId

# 目标组
$tgList = (Invoke-Aws @('elbv2', 'describe-target-groups', '--names', 'app-tg-web')).TargetGroups
$tg = $tgList | Select-Object -First 1
$tgArn = if ($tg) { $tg.TargetGroupArn } else { $null }

# 目标健康状态（真实后端机 ID）
$realTargets = @()
if ($tgArn) {
    $th = Invoke-Aws @('elbv2', 'describe-target-health', '--target-group-arn', $tgArn)
    if ($th.TargetHealthDescriptions) {
        $realTargets = @($th.TargetHealthDescriptions | Where-Object { $_.Target.Id -like 'i-*' } | ForEach-Object { $_.Target.Id })
    }
}

# 负载均衡器
$albList = (Invoke-Aws @('elbv2', 'describe-load-balancers', '--names', 'app-alb')).LoadBalancers
$alb = $albList | Select-Object -First 1
$albArn = if ($alb) { $alb.LoadBalancerArn } else { $null }

# 监听器
$listener = $null
if ($albArn) {
    $ls = (Invoke-Aws @('elbv2', 'describe-listeners', '--load-balancer-arn', $albArn)).Listeners
    $listener = $ls | Where-Object { $_.Port -eq 80 } | Select-Object -First 1
}

# 启动配置
$lcList = (Invoke-Aws @('autoscaling', 'describe-launch-configurations', '--launch-configuration-names', 'app-lc-web')).LaunchConfigurations
$lc = $lcList | Select-Object -First 1

# 自动扩缩组
$asgList = (Invoke-Aws @('autoscaling', 'describe-auto-scaling-groups', '--auto-scaling-group-names', 'app-asg-web')).AutoScalingGroups
$asg = $asgList | Select-Object -First 1

$checks = @(
    @{ N = 1; P = 15; D = '目标组 app-tg-web 存在：HTTP / 80 / 在 app-vpc 内'; Ok = { $tg -and $tg.Protocol -eq 'HTTP' -and $tg.Port -eq 80 -and $tg.VpcId -eq $vpcId } },
    @{ N = 2; P = 15; D = '目标组已注册两台真实后端机'; Ok = { $realTargets.Count -ge 2 } },
    @{ N = 3; P = 15; D = '应用负载均衡器 app-alb 存在：面向公网、application 类型'; Ok = { $alb -and $alb.Scheme -eq 'internet-facing' -and $alb.Type -eq 'application' } },
    @{ N = 4; P = 10; D = 'ALB 同时挂在两个公有子网 app-public-1 / 2'; Ok = { $alb -and ($alb.AvailabilityZones.SubnetId -contains $pub1) -and ($alb.AvailabilityZones.SubnetId -contains $pub2) } },
    @{ N = 5; P = 15; D = '80 端口监听器默认转发到 app-tg-web'; Ok = { $listener -and $listener.DefaultActions[0].TargetGroupArn -eq $tgArn } },
    @{ N = 6; P = 10; D = '启动配置 app-lc-web：t3.micro + 密钥 app-key'; Ok = { $lc -and $lc.InstanceType -eq 't3.micro' -and $lc.KeyName -eq 'app-key' } },
    @{ N = 7; P = 10; D = 'ASG app-asg-web：最少 2 / 最多 4 / 期望 2'; Ok = { $asg -and $asg.MinSize -eq 2 -and $asg.MaxSize -eq 4 -and $asg.DesiredCapacity -eq 2 } },
    @{ N = 8; P = 10; D = 'ASG 已关联目标组 app-tg-web'; Ok = { $asg -and ($asg.TargetGroupARNs -contains $tgArn) } }
)

$total = 0; $got = 0
Write-Host ""
Write-Host ("{0,-4}{1,-46}{2,-6}{3}" -f '序号', '检查项', '分值', '结果')
Write-Host ('-' * 72)
foreach ($c in $checks) {
    $total += $c.P
    $pass = $false
    try { $pass = [bool](& $c.Ok) } catch { $pass = $false }
    if ($pass) { $got += $c.P }
    $color = if ($pass) { 'Green' } else { 'Red' }
    $mark = if ($pass) { 'PASS' } else { 'FAIL' }
    Write-Host ("{0,-4}{1,-46}{2,-6}{3}" -f $c.N, $c.D, $c.P, $mark) -ForegroundColor $color
}
Write-Host ('-' * 72)
$rate = [math]::Round($got / $total * 100)
Write-Host ("得分：{0} / {1}   （{2}%）" -f $got, $total, $rate) -ForegroundColor Cyan
if ($got -eq $total) { Write-Host "`n满分。重置后限时 30 分钟不看任务书再做一遍。" -ForegroundColor Green }
elseif ($got -ge 60) { Write-Host "`n及格，只补 FAIL 项。" -ForegroundColor Yellow }
else { Write-Host "`n先别急着看答案，逐条核对：目标组、后端注册、ALB 子网、监听器、ASG 数量。" -ForegroundColor Red }
Write-Host ""
