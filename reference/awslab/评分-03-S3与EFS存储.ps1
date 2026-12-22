# 评分-03-S3与EFS存储.ps1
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
function TagVal($tags, $key) {
    if (-not $tags) { return $null }
    $t = $tags | Where-Object { $_.Key -eq $key }
    if ($t) { return $t.Value } else { return $null }
}

Write-Host "`n=== 正在收集存储资源 ===" -ForegroundColor DarkCyan

$buckets = (Invoke-Aws @('s3api', 'list-buckets')).Buckets
$b = $buckets | Where-Object { $_.Name -eq 'app-data' } | Select-Object -First 1
$bTags = if ($b) { (Invoke-Aws @('s3api', 'get-bucket-tagging', '--bucket', $b.Name)).TagSet } else { $null }
$bVer  = if ($b) { Invoke-Aws @('s3api', 'get-bucket-versioning', '--bucket', $b.Name) } else { $null }
$objs  = if ($b) { (Invoke-Aws @('s3api', 'list-objects', '--bucket', $b.Name)).Contents } else { $null }
$index = $objs | Where-Object { $_.Key -eq 'index.html' } | Select-Object -First 1

$fsList = (Invoke-Aws @('efs', 'describe-file-systems')).FileSystems
$fs  = $fsList | Where-Object { $_.Name -eq 'app-efs' } | Select-Object -First 1
$mt  = if ($fs) { (Invoke-Aws @('efs', 'describe-mount-targets', '--file-system-id', $fs.FileSystemId)).MountTargets } else { $null }

$checks = @(
    @{ N = 1; P = 15; D = 'S3 桶 app-data 存在且 Name 标签正确'; Ok = { $b -and (TagVal $bTags 'Name') -eq 'app-data' } },
    @{ N = 2; P = 15; D = '桶已开启版本控制（Enabled）'; Ok = { $bVer -and $bVer.Status -eq 'Enabled' } },
    @{ N = 3; P = 15; D = '桶内已上传对象 index.html'; Ok = { $index } },
    @{ N = 4; P = 10; D = 'index.html 内容非空'; Ok = { $index -and [int]$index.Size -gt 0 } },
    @{ N = 5; P = 20; D = 'EFS 文件系统 app-efs 存在且 Name 标签正确'; Ok = { $fs -and (TagVal $fs.Tags 'Name') -eq 'app-efs' } },
    @{ N = 6; P = 15; D = 'EFS 已挂到一个有效子网（挂载目标）'; Ok = { $mt -and ($null -ne $mt.SubnetId) } },
    @{ N = 7; P = 10; D = '桶与 EFS 都打了 Env=lab 标签'; Ok = { (TagVal $bTags 'Env') -eq 'lab' -and (TagVal $fs.Tags 'Env') -eq 'lab' } }
)

$total = 0; $got = 0
Write-Host ""
Write-Host ("{0,-4}{1,-42}{2,-6}{3}" -f '序号', '检查项', '分值', '结果')
Write-Host ('-' * 70)
foreach ($c in $checks) {
    $total += $c.P
    $pass = $false
    try { $pass = [bool](& $c.Ok) } catch { $pass = $false }
    if ($pass) { $got += $c.P }
    $color = if ($pass) { 'Green' } else { 'Red' }
    $mark = if ($pass) { 'PASS' } else { 'FAIL' }
    Write-Host ("{0,-4}{1,-42}{2,-6}{3}" -f $c.N, $c.D, $c.P, $mark) -ForegroundColor $color
}
Write-Host ('-' * 70)
$rate = [math]::Round($got / $total * 100)
Write-Host ("得分：{0} / {1}   （{2}%）" -f $got, $total, $rate) -ForegroundColor Cyan
if ($got -eq $total) { Write-Host "`n满分。重置后限时 25 分钟不看任务书再做一遍。" -ForegroundColor Green }
elseif ($got -ge 60) { Write-Host "`n及格，只补 FAIL 项。" -ForegroundColor Yellow }
else { Write-Host "`n先别急着看答案，逐条核对：桶名、版本控制、对象、EFS 挂载目标。" -ForegroundColor Red }
Write-Host ""
