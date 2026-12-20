# Render the panel design preview to PNGs (full screen and zoomed crop).
# Usage: powershell -File preview\render.ps1
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$chrome = 'C:\Program Files\Google\Chrome\Application\chrome.exe'
$page = 'file:///' + ($here -replace '\\', '/') + '/preview.html'
$out = Join-Path $here 'out'
New-Item -ItemType Directory -Force $out | Out-Null

function Render-Shot($url, $file, $size) {
    # Chrome logs harmless warnings to stderr; do not treat them as errors.
    $ErrorActionPreference = 'Continue'
    & $chrome --headless=new --disable-gpu --hide-scrollbars --allow-file-access-from-files `
        --virtual-time-budget=3000 --window-size=$size --screenshot="$file" $url 2>$null | Out-Null
    Write-Host "Saved $file"
}

Render-Shot $page (Join-Path $out 'full.png') '1920,1080'
Render-Shot ($page + '?zoom=1') (Join-Path $out 'zoom.png') '1380,570'
Render-Shot ($page + '?zoom=2') (Join-Path $out 'closeup.png') '840,770'
Render-Shot ($page + '?scene=garage') (Join-Path $out 'garage-full.png') '1920,1080'
Render-Shot ($page + '?scene=garage&zoom=2') (Join-Path $out 'garage-closeup.png') '840,770'
Render-Shot ($page + '?scene=garage&zoom=2&hide=1') (Join-Path $out 'garage-closeup-hidden.png') '840,770'
