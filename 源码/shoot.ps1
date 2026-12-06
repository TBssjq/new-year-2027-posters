# 无头 Edge 批量截图 + 300dpi 导出
$ErrorActionPreference = "Continue"
$d = Split-Path -Parent $MyInvocation.MyCommand.Path
$out = Join-Path $d "out"
$edge = "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
$py = "C:\Users\65329\.workbuddy\binaries\python\envs\default\Scripts\python.exe"

# 传入编号过滤，如 .\shoot.ps1 01 05
$filter = $args

# 把本地库同步到 out/vendor/（成品页用 ../vendor/ 引用，缺了会静默失效）
$srcVendor = Join-Path $d "vendor"
$dstVendor = Join-Path $out "vendor"
if ((Test-Path $srcVendor) -and -not (Test-Path $dstVendor)) {
  New-Item -ItemType Directory -Force -Path $dstVendor | Out-Null
  Copy-Item (Join-Path $srcVendor "*") $dstVendor -Force
}

$htmls = Get-ChildItem (Join-Path $out "html") -Filter "_r_*.html"
foreach ($h in $htmls) {
  $name = $h.BaseName -replace '^_r_', ''
  if ($filter.Count -gt 0) {
    $hit = $false
    foreach ($f in $filter) { if ($name -like "*$f*") { $hit = $true } }
    if (-not $hit) { continue }
  }
  $shot = Join-Path $out ("_shot_" + $name + ".png")
  if (Test-Path $shot) { Remove-Item $shot -Force }
  $url = "file:///" + ($h.FullName -replace '\\','/')
  Start-Process -FilePath $edge -ArgumentList `
    '--headless=new','--hide-scrollbars','--force-device-scale-factor=1',`
    '--allow-file-access-from-files',`
    '--window-size=2362,3543',"--screenshot=$shot",$url -Wait -NoNewWindow
  if (Test-Path $shot) {
    Write-Host ("SHOT  " + $name)
  } else {
    Write-Host ("FAIL  " + $name)
  }
}

& $py (Join-Path $d "export.py") @filter
