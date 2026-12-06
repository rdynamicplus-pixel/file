# يحط ملفات الأسبوع 1 و 2 بمجلدات level 5 و level7 على سطح المكتب
# Places week 1-2 files into the level folders on the Desktop.
$ErrorActionPreference = 'Stop'
$desk = [Environment]::GetFolderPath('Desktop')
$dl   = Join-Path $env:USERPROFILE 'Downloads'
$tmp  = Join-Path $env:TEMP 'arabic-b-files'
if (Test-Path $tmp) { Remove-Item $tmp -Recurse -Force }
New-Item -ItemType Directory -Path $tmp | Out-Null

foreach ($n in '5','7') {
    $zip = Get-ChildItem -Path $dl -Filter "level-$n*.zip" | Sort-Object LastWriteTime -Descending | Select-Object -First 1
    if (-not $zip) { Write-Host "ما لقيت level-$n.zip بمجلد Downloads" -ForegroundColor Red; continue }
    Expand-Archive -Path $zip.FullName -DestinationPath $tmp -Force
    $src = Join-Path $tmp "level $n"
    # المجلد على سطح المكتب: level 5 / level5 / level 7 / level7
    $dst = Get-ChildItem -Path $desk -Directory | Where-Object { $_.Name -match "^level\s*$n$" } | Select-Object -First 1
    if (-not $dst) { $dst = New-Item -ItemType Directory -Path (Join-Path $desk "level $n") }
    $bbt = Get-ChildItem -Path $dst.FullName -Directory | Where-Object { $_.Name -match '^BBT$' } | Select-Object -First 1
    if (-not $bbt) { $bbt = New-Item -ItemType Directory -Path (Join-Path $dst.FullName 'BBT') }
    Copy-Item -Path (Join-Path $src 'BBT\*') -Destination $bbt.FullName -Force
    $plans = Join-Path $dst.FullName 'Daily Plans'
    if (-not (Test-Path $plans)) { New-Item -ItemType Directory -Path $plans | Out-Null }
    Copy-Item -Path (Join-Path $src 'Daily Plans\*') -Destination $plans -Force
    Write-Host "تم: $($dst.Name) -> BBT ($((Get-ChildItem $bbt.FullName).Count) ملف) و Daily Plans" -ForegroundColor Green
}
Remove-Item $tmp -Recurse -Force
Write-Host "خلصنا" -ForegroundColor Green
