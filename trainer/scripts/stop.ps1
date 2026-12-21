$root=Split-Path -Parent $PSScriptRoot
& wsl -d Ubuntu -u root -- systemctl stop gameday-control 2>$null
Get-ChildItem -LiteralPath (Join-Path $root 'runtime') -Filter '*.pid' -ErrorAction SilentlyContinue | ForEach-Object {
  $savedId=[int](Get-Content -LiteralPath $_.FullName -Raw).Trim()
  $proc=Get-CimInstance Win32_Process -Filter "ProcessId=$savedId" -ErrorAction SilentlyContinue
  if($proc -and $proc.CommandLine -like '*moto.server*'){Stop-Process -Id $savedId -Force -ErrorAction SilentlyContinue}
}
& docker exec gameday-efs rpc.nfsd 0 2>$null | Out-Null
& docker compose -f (Join-Path $root 'compose.yaml') stop
$instances='gameday-ec2-a1','gameday-ec2-a2','gameday-ec2-b1','gameday-ec2-b2'
foreach($name in $instances){& docker stop $name 2>$null | Out-Null}
Write-Host 'GameDay 已停止。RDS、EFS、API 数据文件均保留；其他项目未停止。' -ForegroundColor Green
