$toDelete = @(
    "C:\Users\adm\Downloads\drivers\whql-amd-software-adrenalin-edition-23.7.2-win10-win11-july25.exe",
    "C:\Users\adm\Downloads\drivers\tor-browser-windows-x86_64-portable-15.0.4.exe",
    "C:\Users\adm\AppData\Local\npm-cache",
    "C:\Users\adm\AppData\Local\eve-online\packages\eve-online-1.17.10-full.nupkg",
    "C:\Users\adm\AppData\Local\Microsoft\Windows\Explorer\thumbcache_*.db",
    "C:\Users\adm\AppData\Local\Google\Chrome\User Data\Default\Cache"
)

$freed = 0
foreach ($p in $toDelete) {
    $items = Get-Item $p -Force -ErrorAction SilentlyContinue
    if (-not $items) { Write-Host "SKIP (not found): $p"; continue }
    foreach ($item in $items) {
        $sz = if ($item.PSIsContainer) {
            (Get-ChildItem $item.FullName -Recurse -File -Force -ErrorAction SilentlyContinue | Measure-Object Length -Sum).Sum
        } else { $item.Length }
        try {
            Remove-Item $item.FullName -Recurse -Force -ErrorAction Stop
            $freed += $sz
            Write-Host ("DELETED: {0} ({1} MB)" -f $item.FullName, [math]::Round($sz/1MB,1))
        } catch {
            Write-Host ("FAILED: {0} - {1}" -f $item.FullName, $_.Exception.Message)
        }
    }
}

Write-Host ("`nTotal freed: {0} GB" -f [math]::Round($freed/1GB, 2)) -ForegroundColor Green