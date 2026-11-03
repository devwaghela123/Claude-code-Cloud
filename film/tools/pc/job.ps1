# Runs every job in render/pc/ that has no result yet (render/results/<name>.json), oldest name first.
# A job file: {"name": "...", "steps": ["<powershell command>", ...], "outputs": ["film/out/drafts/..."]}
# Placeholders in steps: {BLENDER} {PY} {FFMPEG} {REPO} {ROOT} {OUT}
# Tools are portable and live in "<avitor rendering>\tools"; nothing is installed into Windows.
$ErrorActionPreference = "Continue"
$root = $env:AV_ROOT
$repo = $env:GITHUB_WORKSPACE
$tools = Join-Path $root "tools"
$work = Join-Path $root "work"
New-Item -ItemType Directory -Force -Path $tools, $work, "$repo\render\results\videos", "$repo\film\out\drafts" | Out-Null

$BV = "5.2.2"
$blenderDir = Join-Path $tools "blender\blender-$BV-windows-x64"
$blender = Join-Path $blenderDir "blender.exe"
$py = Join-Path $blenderDir "5.2\python\bin\python.exe"
$ffmpegDir = Join-Path $tools "ffmpeg"

function Ensure-Tools {
  if (-not (Test-Path $blender)) {
    Write-Host "Downloading Blender $BV (portable)"
    New-Item -ItemType Directory -Force -Path (Join-Path $tools "blender") | Out-Null
    $zip = Join-Path $tools "blender.zip"
    Invoke-WebRequest -Uri "https://download.blender.org/release/Blender5.2/blender-$BV-windows-x64.zip" -OutFile $zip
    tar -xf $zip -C (Join-Path $tools "blender")
    Remove-Item $zip
    & $py -m pip install -q --disable-pip-version-check opencv-python-headless pillow
  }
  if (-not (Get-ChildItem -Path $ffmpegDir -Recurse -Filter ffmpeg.exe -ErrorAction SilentlyContinue)) {
    Write-Host "Downloading ffmpeg (portable)"
    New-Item -ItemType Directory -Force -Path $ffmpegDir | Out-Null
    $zip = Join-Path $ffmpegDir "ffmpeg.zip"
    Invoke-WebRequest -Uri "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip" -OutFile $zip
    tar -xf $zip -C $ffmpegDir
    Remove-Item $zip
  }
}

Ensure-Tools
$ffmpeg = (Get-ChildItem -Path $ffmpegDir -Recurse -Filter ffmpeg.exe | Select-Object -First 1).FullName
$env:Path = "$(Split-Path $ffmpeg);$env:Path"

$jobs = Get-ChildItem "$repo\render\pc\*.json" | Sort-Object Name
foreach ($jf in $jobs) {
  $job = Get-Content $jf.FullName -Raw | ConvertFrom-Json
  $name = $job.name
  $resFile = "$repo\render\results\$name.json"
  if (Test-Path $resFile) { continue }
  if ($env:JOB -and -not ($jf.FullName -like "*$($env:JOB.Replace('/', '\'))")) { continue }
  $out = Join-Path $work $name
  New-Item -ItemType Directory -Force -Path $out | Out-Null
  $log = "$repo\render\results\$name.log"
  "job $name on $env:COMPUTERNAME $(Get-Date -Format s)" | Out-File $log -Encoding utf8
  $t0 = Get-Date
  $status = "ok"
  $times = @()
  foreach ($s in $job.steps) {
    # "& 'path'" so PowerShell runs the program instead of reading the quoted path as text
    $cmd = $s.Replace("{BLENDER}", "& '$blender'").Replace("{PY}", "& '$py'").Replace("{FFMPEG}", "& '$ffmpeg'")
    $cmd = $cmd.Replace("{FFMPEG_PATH}", $ffmpeg)
    $cmd = $cmd.Replace("{REPO}", $repo).Replace("{ROOT}", $root).Replace("{OUT}", $out)
    $ts = Get-Date
    "`n>>> $cmd" | Out-File $log -Append -Encoding utf8
    $lines = & powershell -NoProfile -Command $cmd 2>&1
    $code = $LASTEXITCODE
    $lines | Select-Object -Last 120 | Out-File $log -Append -Encoding utf8
    $lines | Select-Object -Last 40 | ForEach-Object { Write-Host $_ }
    $times += [math]::Round(((Get-Date) - $ts).TotalSeconds, 1)
    if ($code -ne 0) { $status = "failed (exit $code)"; break }
  }
  foreach ($o in $job.outputs) {
    $src = Join-Path $out (Split-Path $o -Leaf)
    if (Test-Path $src) { Copy-Item $src (Join-Path $repo $o) -Force }
  }
  $gpu = (Get-CimInstance Win32_VideoController | Select-Object -ExpandProperty Name) -join ", "
  @{ name = $name; status = $status; seconds = [math]::Round(((Get-Date) - $t0).TotalSeconds, 1); step_seconds = $times;
     gpu = $gpu; finished = (Get-Date -Format s) } | ConvertTo-Json | Out-File $resFile -Encoding utf8
  Write-Host "$name -> $status"
}
