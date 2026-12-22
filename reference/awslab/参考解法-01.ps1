# 参考解法 01 —— 先自己做，卡住 20 分钟以上再看
# 用法：在练习场窗口运行 .\参考解法-01.ps1

$awsExe = 'C:\Users\<用户名>\AppData\Local\Programs\Amazon\AWSCLIV2\aws.exe'
$ep = 'http://127.0.0.1:5000'

function awsx { & $awsExe --endpoint-url $ep --profile lab @args }

Write-Host "1/8 建 VPC" -ForegroundColor Cyan
$vpc = awsx ec2 create-vpc --cidr-block 10.10.0.0/16 `
    --tag-specifications 'ResourceType=vpc,Tags=[{Key=Name,Value=app-vpc}]' `
    --query 'Vpc.VpcId' --output text

Write-Host "2/8 建互联网网关并附加" -ForegroundColor Cyan
$igw = awsx ec2 create-internet-gateway `
    --tag-specifications 'ResourceType=internet-gateway,Tags=[{Key=Name,Value=app-igw}]' `
    --query 'InternetGateway.InternetGatewayId' --output text
awsx ec2 attach-internet-gateway --internet-gateway-id $igw --vpc-id $vpc | Out-Null

Write-Host "3/8 建 4 个子网（公有跨 2 个 AZ）" -ForegroundColor Cyan
$pub1 = awsx ec2 create-subnet --vpc-id $vpc --cidr-block 10.10.1.0/24 --availability-zone us-east-1a `
    --tag-specifications 'ResourceType=subnet,Tags=[{Key=Name,Value=app-public-1}]' `
    --query 'Subnet.SubnetId' --output text
$pub2 = awsx ec2 create-subnet --vpc-id $vpc --cidr-block 10.10.2.0/24 --availability-zone us-east-1b `
    --tag-specifications 'ResourceType=subnet,Tags=[{Key=Name,Value=app-public-2}]' `
    --query 'Subnet.SubnetId' --output text
$priv1 = awsx ec2 create-subnet --vpc-id $vpc --cidr-block 10.10.11.0/24 --availability-zone us-east-1a `
    --tag-specifications 'ResourceType=subnet,Tags=[{Key=Name,Value=app-private-1}]' `
    --query 'Subnet.SubnetId' --output text
$priv2 = awsx ec2 create-subnet --vpc-id $vpc --cidr-block 10.10.12.0/24 --availability-zone us-east-1b `
    --tag-specifications 'ResourceType=subnet,Tags=[{Key=Name,Value=app-private-2}]' `
    --query 'Subnet.SubnetId' --output text

Write-Host "4/8 建公有路由表" -ForegroundColor Cyan
$rt = awsx ec2 create-route-table --vpc-id $vpc `
    --tag-specifications 'ResourceType=route-table,Tags=[{Key=Name,Value=app-rt-public}]' `
    --query 'RouteTable.RouteTableId' --output text

Write-Host "5/8 加默认路由 0.0.0.0/0 → igw" -ForegroundColor Cyan
awsx ec2 create-route --route-table-id $rt --destination-cidr-block 0.0.0.0/0 --gateway-id $igw | Out-Null

Write-Host "6/8 关联两个公有子网" -ForegroundColor Cyan
awsx ec2 associate-route-table --route-table-id $rt --subnet-id $pub1 | Out-Null
awsx ec2 associate-route-table --route-table-id $rt --subnet-id $pub2 | Out-Null

Write-Host "7/8 建安全组" -ForegroundColor Cyan
$sg = awsx ec2 create-security-group --group-name app-sg-web --description 'web tier' --vpc-id $vpc `
    --tag-specifications 'ResourceType=security-group,Tags=[{Key=Name,Value=app-sg-web}]' `
    --query 'GroupId' --output text

Write-Host "8/8 放行 80 / 443" -ForegroundColor Cyan
awsx ec2 authorize-security-group-ingress --group-id $sg --protocol tcp --port 80 --cidr 0.0.0.0/0 | Out-Null
awsx ec2 authorize-security-group-ingress --group-id $sg --protocol tcp --port 443 --cidr 0.0.0.0/0 | Out-Null

Write-Host "`n完成：VPC=$vpc  IGW=$igw  RT=$rt  SG=$sg" -ForegroundColor Green
