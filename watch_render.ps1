param(
    [string]$Video = "tommy",
    [int]$Total = 503
)
$dir = Join-Path $PSScriptRoot "videos\$Video\${Video}_frames"
$t0 = Get-Date
$startCnt = (Get-ChildItem $dir -Filter "f_*.png" -ErrorAction SilentlyContinue).Count
Write-Host "Watching $dir ($Total total frames)... Press Ctrl+C to exit.`n" -ForegroundColor Cyan
while ($true) {
    $cnt = (Get-ChildItem $dir -Filter "f_*.png" -ErrorAction SilentlyContinue).Count
    $pct = [math]::Min(100, [math]::Round(100.0 * $cnt / [math]::Max($Total, 1), 1))
    $elapsed = ((Get-Date) - $t0).TotalSeconds
    $doneNow = $cnt - $startCnt
    $eta = if ($doneNow -gt 0) {
        $secPerF = $elapsed / $doneNow
        $rem = [math]::Max(0, ($Total - $cnt) * $secPerF)
        "{0:mm\:ss}" -f [TimeSpan]::FromSeconds($rem)
    } else { "calc..." }
    $barLen = 30
    $fill = [int]([math]::Round($barLen * $pct / 100.0))
    $bar = ("#" * $fill) + ("-" * ($barLen - $fill))
    Write-Host "`r[$bar] $cnt / $Total ($pct%) | ETA: $eta   " -NoNewline -ForegroundColor Green
    if ($cnt -ge $Total) {
        Write-Host "`nDONE! All $Total frames rendered." -ForegroundColor Yellow
        break
    }
    Start-Sleep -Seconds 2
}
