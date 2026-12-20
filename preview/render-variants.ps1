# Render each design variation (preview/variants/vN.html) as a garage and a
# battle close-up: preview/out/variant-N-garage.png, variant-N-battle.png.
# Usage: powershell -File preview\render-variants.ps1 [count]
param([int]$count = 4)
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$chrome = 'C:\Program Files\Google\Chrome\Application\chrome.exe'
$page = 'file:///' + ($here -replace '\\', '/') + '/preview.html'
$out = Join-Path $here 'out'
New-Item -ItemType Directory -Force $out | Out-Null
$ErrorActionPreference = 'Continue'
foreach ($n in 1..$count) {
    foreach ($scene in @('garage', 'battle')) {
        $q = if ($scene -eq 'garage') { "?scene=garage&zoom=2&variant=$n" } else { "?zoom=2&variant=$n" }
        $file = Join-Path $out "variant-$n-$scene.png"
        & $chrome --headless=new --disable-gpu --hide-scrollbars --allow-file-access-from-files `
            --virtual-time-budget=3000 --window-size=840,770 --screenshot="$file" ($page + $q) 2>$null | Out-Null
        Write-Host "Saved $file"
    }
}
