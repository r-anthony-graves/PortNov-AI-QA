# Asks for the API key (hidden while you paste), saves it to .env, then runs the tests.
$envPath = Join-Path $PSScriptRoot '.env'

$key = "$(Read-Host 'Paste your API key, then press Enter' -MaskInput)".Trim()
if (-not $key) { Write-Host 'Nothing was entered. The file was not changed.'; return }
if ($key -match '[\s"'']|\.ps1') {
    Write-Host 'That looks like a command or a sentence, not an API key. The file was not changed.'
    Write-Host 'Copy the key itself, run this script again, and paste it at the prompt.'
    return
}

$lines = Get-Content $envPath | ForEach-Object { if ($_ -like 'PLATE_API_KEY=*') { "PLATE_API_KEY=`"$key`"" } else { $_ } }
$lines | Set-Content $envPath
Write-Host "Saved a $($key.Length)-character key to .env. Running the tests..."

Push-Location $PSScriptRoot
try { npx playwright test } finally { Pop-Location }
