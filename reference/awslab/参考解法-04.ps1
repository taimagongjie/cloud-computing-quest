# 参考解法 04 —— 先自己做，卡住 20 分钟以上再看
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$awsExe = 'C:\Users\<用户名>\AppData\Local\Programs\Amazon\AWSCLIV2\aws.exe'
$ep = 'http://127.0.0.1:5000'
function awsx { & $awsExe --endpoint-url $ep --profile lab @args }

# 0. 先把任务 02 的两台 Web 机建出来（解法 02 内部会先建任务 01 的网络）
& (Join-Path $root '参考解法-02.ps1')

$vpc  = awsx ec2 describe-vpcs --filters "Name=tag:Name,Values=app-vpc" --query 'Vpcs[0].VpcId' --output text
$pub1 = awsx ec2 describe-subnets --filters "Name=tag:Name,Values=app-public-1" --query 'Subnets[0].SubnetId' --output text
$pub2 = awsx ec2 describe-subnets --filters "Name=tag:Name,Values=app-public-2" --query 'Subnets[0].SubnetId' --output text
$sg   = awsx ec2 describe-security-groups --filters "Name=group-name,Values=app-sg-web" --query 'SecurityGroups[0].GroupId' --output text
$i1   = awsx ec2 describe-instances --filters "Name=tag:Name,Values=app-web-1" --query 'Reservations[0].Instances[0].InstanceId' --output text
$i2   = awsx ec2 describe-instances --filters "Name=tag:Name,Values=app-web-2" --query 'Reservations[0].Instances[0].InstanceId' --output text

Write-Host "1/6 建目标组 app-tg-web（HTTP:80，健康检查路径 /）" -ForegroundColor Cyan
$tg = awsx elbv2 create-target-group --name app-tg-web --protocol HTTP --port 80 --vpc-id $vpc `
    --health-check-path / --health-check-interval-seconds 10 --query 'TargetGroups[0].TargetGroupArn' --output text

Write-Host "2/6 把两台 Web 机注册到目标组" -ForegroundColor Cyan
awsx elbv2 register-targets --target-group-arn $tg --targets "Id=$i1,Port=80" "Id=$i2,Port=80" | Out-Null

Write-Host "3/6 建应用负载均衡器 app-alb（跨两个公有子网）" -ForegroundColor Cyan
$alb = awsx elbv2 create-load-balancer --name app-alb --scheme internet-facing --type application `
    --subnets $pub1 $pub2 --security-groups $sg --query 'LoadBalancers[0].LoadBalancerArn' --output text

Write-Host "4/6 建 80 端口监听器，默认转发到目标组" -ForegroundColor Cyan
awsx elbv2 create-listener --load-balancer-arn $alb --protocol HTTP --port 80 `
    --default-actions "Type=forward,TargetGroupArn=$tg" | Out-Null

Write-Host "5/6 建启动配置 app-lc-web（新机按这个模板生成）" -ForegroundColor Cyan
awsx autoscaling create-launch-configuration --launch-configuration-name app-lc-web `
    --image-id ami-0abcdef1234567890 --instance-type t3.micro --key-name app-key --security-groups $sg | Out-Null

Write-Host "6/6 建自动扩缩组 app-asg-web（最少2 / 最多4 / 期望2，挂目标组）" -ForegroundColor Cyan
awsx autoscaling create-auto-scaling-group --auto-scaling-group-name app-asg-web `
    --launch-configuration-name app-lc-web `
    --min-size 2 --max-size 4 --desired-capacity 2 `
    --vpc-zone-identifier "$pub1,$pub2" --target-group-arns $tg | Out-Null

Write-Host "`n完成：ALB=$alb  TG=$tg  公有子网=$pub1,$pub2" -ForegroundColor Green
