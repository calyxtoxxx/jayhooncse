$ErrorActionPreference = 'Stop'
$f = 'E:\jayhoon cse\atlas\web\app.js'
$lines = Get-Content $f
for ($i = 0; $i -lt $lines.Count; $i++) {
    if ($lines[$i] -match '^\s*const key = `s\$\{color\}') {
        $lines[$i] = '  const key = `s${color}${opts ? JSON.stringify(opts) : ''''}`;'
        Write-Output ("fixed line " + ($i + 1))
    }
}
Set-Content -LiteralPath $f -Value $lines
node --check $f
if ($LASTEXITCODE -eq 0) { Write-Output 'SYNTAX OK' }
