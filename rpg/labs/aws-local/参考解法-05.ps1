# 参考解法 05 —— 先自己做，卡住 20 分钟以上再看
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$awsExe = 'C:\Users\<用户名>\AppData\Local\Programs\Amazon\AWSCLIV2\aws.exe'
$ep = 'http://127.0.0.1:5000'
function awsx { & $awsExe --endpoint-url $ep --profile lab @args }

Write-Host "1/1 建 RDS 数据库实例 app-db（MySQL / t3.micro / 20GB）" -ForegroundColor Cyan
awsx rds create-db-instance `
    --db-instance-identifier app-db `
    --engine mysql `
    --db-instance-class db.t3.micro `
    --allocated-storage 20 `
    --master-username admin `
    --master-user-password 'LabPassw0rd!' `
    --tags '[{"Key":"Name","Value":"app-db"},{"Key":"Env","Value":"lab"}]'

Write-Host "`n完成：实例=app-db  引擎=mysql  端口=3306" -ForegroundColor Green
