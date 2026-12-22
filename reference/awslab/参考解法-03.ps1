# 参考解法 03 —— 先自己做，卡住 20 分钟以上再看
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$awsExe = 'C:\Users\<用户名>\AppData\Local\Programs\Amazon\AWSCLIV2\aws.exe'
$ep = 'http://127.0.0.1:5000'
function awsx { & $awsExe --endpoint-url $ep --profile lab @args }

# 0. 先把任务 01 的网络建出来（保证自包含）
& (Join-Path $root '参考解法-01.ps1')

$priv1 = awsx ec2 describe-subnets --filters "Name=tag:Name,Values=app-private-1" --query 'Subnets[0].SubnetId' --output text
$sg    = awsx ec2 describe-security-groups --filters "Name=group-name,Values=app-sg-web" --query 'SecurityGroups[0].GroupId' --output text

Write-Host "1/3 建 S3 桶 app-data" -ForegroundColor Cyan
awsx s3 mb s3://app-data
awsx s3api put-bucket-versioning --bucket app-data --versioning-configuration Status=Enabled
awsx s3api put-bucket-tagging --bucket app-data --tagging 'TagSet=[{Key=Name,Value=app-data},{Key=Env,Value=lab}]'
awsx s3 cp (Join-Path $root 'site-index.html') s3://app-data/index.html

Write-Host "2/3 建 EFS 文件系统 app-efs" -ForegroundColor Cyan
$fs = awsx efs create-file-system --creation-token app-efs `
    --tags '[{"Key":"Name","Value":"app-efs"},{"Key":"Env","Value":"lab"}]' `
    --query 'FileSystemId' --output text

Write-Host "3/3 把 EFS 挂到私有子网 app-private-1" -ForegroundColor Cyan
awsx efs create-mount-target --file-system-id $fs --subnet-id $priv1 --security-groups $sg

Write-Host "`n完成：桶=app-data  EFS=$fs  私有子网=$priv1" -ForegroundColor Green
