# NAL floor plans: render .\svg\<recId>.svg (from floorplan_renderer.py) to .\out\<recId>.png with headless Edge.
# Used when the cloud can't write into this folder directly. Fonts load from Google Fonts.
param([string]$Only = "")
$root = $PSScriptRoot
$svgDir = Join-Path $root "svg"; $out = Join-Path $root "out"; $tmp = Join-Path $root "svg\html"
New-Item -ItemType Directory -Force $out, $tmp | Out-Null
$edge = "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
$want = @(); if ($Only) { $want = $Only.Split(",") | ForEach-Object { $_.Trim() } }
Get-ChildItem $svgDir -Filter *.svg | ForEach-Object {
  $rec = $_.BaseName
  if ($want.Count -and -not ($want -contains $rec)) { return }
  $svg = Get-Content $_.FullName -Raw -Encoding UTF8
  $html = "<!doctype html><html><head><meta charset='utf-8'><link rel='preconnect' href='https://fonts.gstatic.com'><link href='https://fonts.googleapis.com/css2?family=Manrope:wght@500..800&display=block' rel='stylesheet'><style>html,body{margin:0;padding:0;width:1080px;height:1080px;overflow:hidden;background:#F4F2F0}svg{display:block}</style></head><body>$svg</body></html>"
  $h = Join-Path $tmp "$rec.html"
  [IO.File]::WriteAllText($h, $html, (New-Object Text.UTF8Encoding $false))
  $png = Join-Path $out "$rec.png"
  if (Test-Path $png) { Remove-Item $png -Force }
  $prof = Join-Path $env:TEMP "nal-edge-prof"
  & $edge --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1 --user-data-dir="$prof" --window-size=1080,1080 --virtual-time-budget=8000 --screenshot="$png" ("file:///" + ($h -replace '\\','/')) 2>$null | Out-Null
  Start-Sleep -Milliseconds 500
  if (Test-Path $png) { "{0}`tOK {1}" -f $rec, (Get-Item $png).Length } else { "{0}`tFAIL" -f $rec }
}
