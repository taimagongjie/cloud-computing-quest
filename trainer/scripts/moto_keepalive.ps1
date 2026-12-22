param([string]$Python)
$ErrorActionPreference='SilentlyContinue'
# 本地 AWS API（moto）守护：端口 5001 没人监听就拉起来，保证赛场随时可用
while($true){
  if(-not (Get-NetTCPConnection -LocalPort 5001 -State Listen -ErrorAction SilentlyContinue)){
    if($Python -and (Test-Path -LiteralPath $Python)){
      Start-Process -FilePath $Python -ArgumentList '-m','moto.server','-H','127.0.0.1','-p','5001' -WindowStyle Hidden
    }
    Start-Sleep -Seconds 8
  }
  Start-Sleep -Seconds 10
}
