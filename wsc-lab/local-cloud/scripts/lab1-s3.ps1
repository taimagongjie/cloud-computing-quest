# Lab 1 · 对象存储与权限
# 用法：powershell -ExecutionPolicy Bypass -File .\scripts\lab1-s3.ps1

$ErrorActionPreference = 'Stop'
$env:AWS_ACCESS_KEY_ID = 'test'
$env:AWS_SECRET_ACCESS_KEY = 'test'
$env:AWS_DEFAULT_REGION = 'us-east-1'
$ep = 'http://127.0.0.1:4566'
$bucket = 'lab-logs'

Write-Host "`n===== Lab 1 · 对象存储 =====`n" -ForegroundColor Cyan

Write-Host "1) 建桶 $bucket" -ForegroundColor Yellow
aws --endpoint-url $ep s3 mb "s3://$bucket" 2>&1 | Out-Host

Write-Host "2) 生成一个文件并上传" -ForegroundColor Yellow
$f = Join-Path $env:TEMP 'lab1.txt'
"实验台验证文件 $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')" | Out-File -FilePath $f -Encoding utf8
aws --endpoint-url $ep s3 cp $f "s3://$bucket/lab1.txt" 2>&1 | Out-Host

Write-Host "3) 列出桶内对象" -ForegroundColor Yellow
aws --endpoint-url $ep s3 ls "s3://$bucket" 2>&1 | Out-Host

Write-Host "4) 生成 60 秒有效的预签名下载链接" -ForegroundColor Yellow
$url = aws --endpoint-url $ep s3 presign "s3://$bucket/lab1.txt" --expires-in 60 2>&1
Write-Host "   $url" -ForegroundColor DarkGray

Write-Host "`n----- 验收 -----" -ForegroundColor Green
$list = aws --endpoint-url $ep s3 ls "s3://$bucket" 2>&1
if ($list -match 'lab1\.txt') {
    Write-Host "[OK] 对象已存在，S3 接口工作正常" -ForegroundColor Green
} else {
    Write-Host "[FAIL] 对象列表里没看到 lab1.txt" -ForegroundColor Red
}

Write-Host @"

自己再练一遍，不看脚本，想做对必须知道：
  · 桶名全局唯一：只能小写字母、数字、连字符，3-63 个字符
  · 预签名 URL 的有效期就是权限的有效期，过期即 403
  · 对象没有"目录"概念，lab1.txt 和 a/b/c.txt 只是键名不同

想加难度：给桶设一条策略，只允许 /public/ 前缀公开读，其余私有。
  aws --endpoint-url $ep s3api put-bucket-policy --bucket $bucket --policy file://policy.json
"@ -ForegroundColor DarkGray