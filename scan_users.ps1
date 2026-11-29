$root = "C:\Users\adm"

Write-Host "=== TOP-20 folders by size ===" -ForegroundColor Cyan
$folders = Get-ChildItem $root -Directory -Force -ErrorAction SilentlyContinue | ForEach-Object {
    $size = (Get-ChildItem $_.FullName -Recurse -File -Force -ErrorAction SilentlyContinue | Measure-Object Length -Sum).Sum
    [PSCustomObject]@{ GB = [math]::Round($size/1GB, 2); Path = $_.FullName }
}
$folders | Sort-Object GB -Descending | Select-Object -First 20 | Format-Table -AutoSize

Write-Host "=== Safe to clean ===" -ForegroundColor Yellow
$safe = @(
    "$root\AppData\Local\Temp",
    "$root\AppData\Local\CrashDumps",
    "$root\AppData\Local\pip\cache",
    "$root\AppData\Local\npm-cache",
    "$root\AppData\Local\pnpm",
    "$root\AppData\Local\Microsoft\Windows\Explorer",
    "$root\AppData\Local\Microsoft\Edge\User Data\Default\Cache",
    "$root\AppData\Local\Google\Chrome\User Data\Default\Cache",
    "$root\AppData\Local\Mozilla\Firefox\Profiles"
)
$rows = foreach ($p in $safe) {
    if (Test-Path $p) {
        $size = (Get-ChildItem $p -Recurse -File -Force -ErrorAction SilentlyContinue | Measure-Object Length -Sum).Sum
        [PSCustomObject]@{ GB = [math]::Round($size/1GB, 2); Path = $p }
    }
}
$rows | Format-Table -AutoSize

Write-Host "=== Large files (>100 MB) ===" -ForegroundColor Magenta
Get-ChildItem $root -Recurse -File -Force -ErrorAction SilentlyContinue |
    Where-Object { $_.Length -gt 100MB } |
    Sort-Object Length -Descending |
    Select-Object -First 30 Length, FullName |
    Format-Table -AutoSize