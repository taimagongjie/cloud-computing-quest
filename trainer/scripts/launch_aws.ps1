try { [Console]::OutputEncoding = [System.Text.Encoding]::UTF8 } catch {}
$env:AWS_ACCESS_KEY_ID = "test"
$env:AWS_SECRET_ACCESS_KEY = "test"
$env:AWS_DEFAULT_REGION = "us-east-1"
$env:AWS_PAGER = ""
$cli = (Get-Command aws -ErrorAction SilentlyContinue).Source
if (-not $cli) { $cli = "$env:USERPROFILE\AppData\Local\Programs\Amazon\AWSCLIV2\aws.exe" }
$global:AWS_LAB_EXE = $cli
function global:aws { & $global:AWS_LAB_EXE --endpoint-url "http://127.0.0.1:5001" @args }
function global:aws-real { & $global:AWS_LAB_EXE @args }
Set-Location (Split-Path -Parent $PSScriptRoot)
Clear-Host
Write-Host "AWS CLI 实训窗口已就绪：us-east-1 / 127.0.0.1:5001" -ForegroundColor Cyan
Write-Host "先敲：aws ec2 describe-vpcs --output table" -ForegroundColor Yellow
Write-Host ""