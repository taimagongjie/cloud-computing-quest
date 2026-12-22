# 参考解法 02 —— 先自己做，卡住 20 分钟以上再看
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$awsExe = 'C:\Users\<用户名>\AppData\Local\Programs\Amazon\AWSCLIV2\aws.exe'
$ep = 'http://127.0.0.1:5000'
function awsx { & $awsExe --endpoint-url $ep --profile lab @args }

# 1. 先把任务 01 的网络建出来（保证自包含）
& (Join-Path $root '参考解法-01.ps1')

$vpc  = awsx ec2 describe-vpcs --filters "Name=tag:Name,Values=app-vpc" --query 'Vpcs[0].VpcId' --output text
$pub1 = awsx ec2 describe-subnets --filters "Name=tag:Name,Values=app-public-1" --query 'Subnets[0].SubnetId' --output text
$pub2 = awsx ec2 describe-subnets --filters "Name=tag:Name,Values=app-public-2" --query 'Subnets[0].SubnetId' --output text
$sg   = awsx ec2 describe-security-groups --filters "Name=group-name,Values=app-sg-web" --query 'SecurityGroups[0].GroupId' --output text
$ud   = (Join-Path $root 'userdata-web.sh') -replace '\\', '/'

Write-Host "2/4 建密钥对 app-key" -ForegroundColor Cyan
awsx ec2 create-key-pair --key-name app-key --query 'KeyMaterial' --output text |
    Out-File (Join-Path $root 'app-key.pem') -Encoding ascii

Write-Host "3/4 起 app-web-1（pub1）" -ForegroundColor Cyan
awsx ec2 run-instances `
    --image-id ami-0abcdef1234567890 --instance-type t3.micro --key-name app-key `
    --security-group-ids $sg --subnet-id $pub1 `
    --user-data "fileb://$ud" `
    --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=app-web-1}]' `
    --query 'Instances[0].InstanceId' --output text

Write-Host "4/4 起 app-web-2（pub2，跨 AZ）" -ForegroundColor Cyan
awsx ec2 run-instances `
    --image-id ami-0abcdef1234567890 --instance-type t3.micro --key-name app-key `
    --security-group-ids $sg --subnet-id $pub2 `
    --user-data "fileb://$ud" `
    --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=app-web-2}]' `
    --query 'Instances[0].InstanceId' --output text

Write-Host "`n完成：VPC=$vpc  SG=$sg  PUB1=$pub1  PUB2=$pub2" -ForegroundColor Green
