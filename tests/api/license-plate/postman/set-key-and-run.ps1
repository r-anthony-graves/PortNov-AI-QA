# Asks for the API key (hidden while you paste), saves it to the local environment file, then runs the tests.
$envPath = Join-Path $PSScriptRoot 'local.postman_environment.json'

$key = "$(Read-Host 'Paste your API key, then press Enter' -MaskInput)".Trim()
if (-not $key) { Write-Host 'Nothing was entered. The file was not changed.'; return }
if ($key -match '[\s"'']|\.ps1') {
    Write-Host 'That looks like a command or a sentence, not an API key. The file was not changed.'
    Write-Host 'Copy the key itself, run this script again, and paste it at the prompt.'
    return
}

if (-not (Test-Path $envPath)) {
    Copy-Item (Join-Path $PSScriptRoot 'local.postman_environment.example.json') $envPath
}
$environment = Get-Content $envPath -Raw | ConvertFrom-Json
($environment.values | Where-Object key -eq 'apiKey').value = $key
$environment | ConvertTo-Json -Depth 5 | Set-Content $envPath
Write-Host "Saved a $($key.Length)-character key. Running the tests..."

postman collection run (Join-Path $PSScriptRoot 'license-plate.postman_collection.json') -e $envPath
