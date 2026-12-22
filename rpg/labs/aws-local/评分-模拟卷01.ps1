# 评分-模拟卷01.ps1 —— 汇总判分：依次跑任务 01–05 的判分脚本并合计
$root = Split-Path -Parent $MyInvocation.MyCommand.Path

$sections = @(
    @{ Name = 'A 网络基础（任务01）'; File = '评分-01-VPC基础.ps1' },
    @{ Name = 'B 计算实例（任务02）'; File = '评分-02-EC2入门.ps1' },
    @{ Name = 'C 存储 S3/EFS（任务03）'; File = '评分-03-S3与EFS存储.ps1' },
    @{ Name = 'D 负载均衡/ASG（任务04）'; File = '评分-04-ELB与ASG.ps1' },
    @{ Name = 'E 数据库 RDS（任务05）'; File = '评分-05-RDS.ps1' }
)

$grandGot = 0; $grandTotal = 0
$rows = @()

foreach ($s in $sections) {
    $path = Join-Path $root $s.File
    $out = ''
    if (Test-Path $path) {
        $out = (& pwsh $path 2>&1 | Out-String)
    } else {
        $out = "缺少判分脚本：$($s.File)"
    }
    $m = [regex]::Match($out, '得分：(\d+)\s*/\s*(\d+)')
    $got = 0; $total = 0
    if ($m.Success) {
        $got = [int]$m.Groups[1].Value
        $total = [int]$m.Groups[2].Value
    }
    $grandGot += $got; $grandTotal += $total
    $rows += [pscustomobject]@{ 模块 = $s.Name; 得分 = $got; 满分 = $total }
}

Write-Host "`n===== 模拟卷 01 汇总判分 =====" -ForegroundColor Cyan
Write-Host ("{0,-26}{1,-8}{2,-8}{3}" -f '模块', '得分', '满分', '结果')
Write-Host ('-' * 56)
foreach ($r in $rows) {
    $mark = if ($r.满分 -gt 0 -and $r.得分 -eq $r.满分) { 'PASS' } else { 'FAIL' }
    $color = if ($mark -eq 'PASS') { 'Green' } else { 'Red' }
    Write-Host ("{0,-26}{1,-8}{2,-8}{3}" -f $r.模块, $r.得分, $r.满分, $mark) -ForegroundColor $color
}
Write-Host ('-' * 56)
$rate = if ($grandTotal -gt 0) { [math]::Round($grandGot / $grandTotal * 100) } else { 0 }
Write-Host ("总分：{0} / {1}   （{2}%）" -f $grandGot, $grandTotal, $rate) -ForegroundColor Cyan

if ($grandGot -eq $grandTotal) {
    Write-Host "`n整套满分。闭卷再做一遍压时间，目标 4 小时内。" -ForegroundColor Green
} elseif ($rate -ge 60) {
    Write-Host "`n及格线以上。按上面 FAIL 的模块逐个补，不要贪新题。" -ForegroundColor Yellow
} else {
    Write-Host "`n还没到及格线。回到任务书 01，先把网络和计算两块练熟再上模拟卷。" -ForegroundColor Red
}
Write-Host ""
