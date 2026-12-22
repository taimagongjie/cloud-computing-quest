# ============================================================
#  容器云模块 · 自动判分（对照省赛「容器云」要求）
#  用法：pwsh -File grade.ps1 [-Ns wsc]
#  前置：kubectl 当前上下文指向 kind-wsc 集群
# ============================================================
param([string]$Ns = "wsc")

$ErrorActionPreference = "Continue"
$script:score = 0
$script:rows = @()

function Add-Check($name, $worth, $ok, $detail) {
  $script:score += if ($ok) { $worth } else { 0 }
  $script:rows += [pscustomobject]@{
    "项目" = $name
    "分值" = $worth
    "结果" = $(if ($ok) { "PASS" } else { "FAIL" })
    "说明" = $detail
  }
}

function Get-Json([string[]]$cmd) {
  try {
    $raw = & kubectl @cmd 2>$null
    if (-not $raw) { return $null }
    return ($raw -join "`n" | ConvertFrom-Json)
  } catch { return $null }
}
function Get-Str([string[]]$cmd) {
  try {
    $raw = & kubectl @cmd 2>$null
    if (-not $raw) { return "" }
    return (($raw -join " ").Trim())
  } catch { return "" }
}

# 1. 命名空间
Add-Check "命名空间 $Ns 存在" 5 ((Get-Str @("get","ns",$Ns,"-o","jsonpath={.metadata.name}")) -eq $Ns) ""

# 2. app-v1
$v1 = Get-Json @("get","deploy","app-v1","-n",$Ns,"-o","json")
$v1Ready = if ($v1) { [int]$v1.status.readyReplicas } else { 0 }
$v1Want  = if ($v1) { [int]$v1.spec.replicas } else { 0 }
Add-Check "app-v1 期望 2 副本且全部就绪" 15 ($v1Ready -eq 2 -and $v1Want -eq 2) "ready=$v1Ready / want=$v1Want"

# 3. app-v2
$v2 = Get-Json @("get","deploy","app-v2","-n",$Ns,"-o","json")
$v2Ready = if ($v2) { [int]$v2.status.readyReplicas } else { 0 }
Add-Check "app-v2 有 1 个就绪副本（灰度版本）" 10 ($v2Ready -eq 1) "ready=$v2Ready"

# 4. Service
$svc = Get-Json @("get","svc","app","-n",$Ns,"-o","json")
$svcSel = if ($svc) { $svc.spec.selector.app } else { "" }
$svcPort = if ($svc) { [int]($svc.spec.ports[0].port) } else { 0 }
Add-Check "Service app：选择器 app=demo、端口 80" 15 ($svcSel -eq "demo" -and $svcPort -eq 80) "selector.app=$svcSel port=$svcPort"

# 5. Ingress
$ing = Get-Json @("get","ingress","app","-n",$Ns,"-o","json")
$ingSvc = ""
if ($ing) { try { $ingSvc = $ing.spec.rules[0].http.paths[0].backend.service.name } catch {} }
Add-Check "Ingress app 指向 Service app" 10 ($ingSvc -eq "app") "backend=$ingSvc"

# 6. HPA
$hpa = Get-Json @("get","hpa","app-v1","-n",$Ns,"-o","json")
$hMin = if ($hpa) { [int]$hpa.spec.minReplicas } else { 0 }
$hMax = if ($hpa) { [int]$hpa.spec.maxReplicas } else { 0 }
$hCpu = if ($hpa) { [int]$hpa.spec.metrics[0].resource.target.averageUtilization } else { 0 }
$hMetric = if ($hpa) { @($hpa.status.currentMetrics).Count -gt 0 } else { $false }
Add-Check "HPA：min 2 / max 5 / CPU 50%，且指标已采集" 15 `
  ($hMin -eq 2 -and $hMax -eq 5 -and $hCpu -eq 50 -and $hMetric) `
  "min=$hMin max=$hMax cpu=$hCpu 指标=$hMetric"

# 7. Secret
$sec = Get-Json @("get","secret","db-secret","-n",$Ns,"-o","json")
$hasPwd = if ($sec) { $null -ne $sec.data.MYSQL_ROOT_PASSWORD } else { $false }
Add-Check "Secret db-secret 含数据库口令" 10 $hasPwd "MYSQL_ROOT_PASSWORD=$hasPwd"

# 8. PVC
$pvc = Get-Json @("get","pvc","app-data","-n",$Ns,"-o","json")
$pvcPhase = if ($pvc) { $pvc.status.phase } else { "" }
Add-Check "PVC app-data 已绑定" 10 ($pvcPhase -eq "Bound") "phase=$pvcPhase"

# 9. NetworkPolicy
$np = Get-Str @("get","networkpolicy","app-allow-web","-n",$Ns,"-o","jsonpath={.metadata.name}")
Add-Check "NetworkPolicy app-allow-web 存在" 5 ($np -eq "app-allow-web") "kind 默认 CNI 不强制策略"

# 10. 端到端分流
$pod = Get-Str @("get","pod","-l","version=v1","-n",$Ns,"-o","jsonpath={.items[0].metadata.name}")
$e2e = ""
$ok10 = $false
if ($pod) {
  $script = 'v1=0;v2=0;i=0;while [ $i -lt 20 ]; do c=$(wget -qO- http://app.' + $Ns + '.svc.cluster.local/); case "$c" in *v1*) v1=$((v1+1));; *v2*) v2=$((v2+1));; esac; i=$((i+1)); done; echo "v1=$v1 v2=$v2"'
  $e2e = Get-Str @("exec",$pod,"-n",$Ns,"--","sh","-c",$script)
  $a = 0; $b = 0
  if ($e2e -match "v1=(\d+)") { $a = [int]$matches[1] }
  if ($e2e -match "v2=(\d+)") { $b = [int]$matches[1] }
  $ok10 = ($a -gt 0 -and $b -gt 0)
}
Add-Check "Service 真的把流量分到两个版本" 5 $ok10 $e2e

# ---------- 输出 ----------
$rows | Format-Table -AutoSize | Out-String -Width 140 | Write-Host
$pct = [int]$script:score
$color = if ($pct -ge 90) { "Green" } elseif ($pct -ge 60) { "Yellow" } else { "Red" }
Write-Host ("总分：" + $pct + " / 100") -ForegroundColor $color
$failed = $rows | Where-Object { $_.结果 -eq "FAIL" }
if ($failed) {
  Write-Host "`n未通过项：" -ForegroundColor Yellow
  $failed | ForEach-Object { Write-Host ("  - " + $_.项目 + "  " + $_.说明) -ForegroundColor Yellow }
} else {
  Write-Host "`n全部通过。" -ForegroundColor Green
}
exit $(if ($pct -ge 90) { 0 } else { 1 })
