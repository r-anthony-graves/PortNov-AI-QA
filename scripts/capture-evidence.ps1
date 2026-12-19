# Captures the response bodies missing from DEF-003 and DEF-004.
# Creates its own template and links on the test site, then deletes them.
# The API key is read from $env:CHATBY_API_KEY and is never printed or saved.
#Requires -Version 7.0
param(
    [string]$BaseUrl = 'https://platform-test.chatby.link',
    [string]$OutDir = (Join-Path (Split-Path $PSScriptRoot -Parent) 'docs/evidence/chatby-link-api')
)
$ErrorActionPreference = 'Stop'
if (-not $env:CHATBY_API_KEY) {
    throw 'CHATBY_API_KEY is not set. Run:  $env:CHATBY_API_KEY = Read-Host -MaskInput "ChatBy API key"'
}

New-Item -ItemType Directory -Force $OutDir | Out-Null
$outFile = Join-Path $OutDir ('evidence-{0:yyyyMMdd-HHmmss}.md' -f (Get-Date))
$templates = "$BaseUrl/api/v1/chat-templates"
$madeTemplates = [System.Collections.Generic.List[string]]::new()
$madeLinks = [System.Collections.Generic.List[string]]::new()   # full link URLs

# Redirects are never followed: the site answers a create with an http:// Location header.
$handler = [System.Net.Http.HttpClientHandler]::new()
$handler.AllowAutoRedirect = $false
$client = [System.Net.Http.HttpClient]::new($handler)
$client.Timeout = [TimeSpan]::FromSeconds(30)

function Send-Request([string]$Method, [string]$Url, $Body) {
    $message = [System.Net.Http.HttpRequestMessage]::new([System.Net.Http.HttpMethod]::new($Method), $Url)
    $message.Headers.Authorization = [System.Net.Http.Headers.AuthenticationHeaderValue]::new("Bearer", $env:CHATBY_API_KEY)
    $message.Headers.Accept.ParseAdd("application/json")
    if ($null -ne $Body) { $message.Content = [System.Net.Http.StringContent]::new($Body, [Text.Encoding]::UTF8, "application/json") }
    $response = $client.SendAsync($message).GetAwaiter().GetResult()
    [pscustomobject]@{
        Status   = [int]$response.StatusCode
        Text     = $response.Content.ReadAsStringAsync().GetAwaiter().GetResult()
        Location = "$($response.Headers.Location)"
    }
}

function Add-Line([string]$Text) { Add-Content -LiteralPath $outFile -Value $Text }

function Protect-Text([string]$Text) {
    $Text = $Text.Replace($env:CHATBY_API_KEY, '<key redacted>')
    $Text = $Text -replace 'cbl_sk_v1\.[A-Za-z0-9_.\-]+', '<key redacted>'
    $Text -replace '("password"\s*:\s*)"[^"]*"', '$1"<redacted>"'
}

function Invoke-Step([string]$Title, [string]$Method, [string]$Url, $Body) {
    $reply = Send-Request $Method $Url $Body
    $text = $reply.Text
    $json = $null
    if ($text) { try { $json = $text | ConvertFrom-Json } catch { $json = $null } }
    $shown = if ($json) { $json | ConvertTo-Json -Depth 20 } elseif ($text) { $text } else { '(empty body)' }
    $sent = if ($null -ne $Body) { $Body } else { '(no body)' }

    Add-Line "`n## $Title`n"
    Add-Line "``$Method $($Url.Substring($BaseUrl.Length))`` returned **$($reply.Status)**"
    if ($reply.Location) { Add-Line "`nLocation header: ``$($reply.Location)``" }
    Add-Line "`nSent:`n`n``````json`n$(Protect-Text $sent)`n```````n`nReceived:`n`n``````json`n$(Protect-Text $shown)`n``````"
    Write-Host ('{0,3}  {1}' -f $reply.Status, $Title)
    [pscustomobject]@{ Status = $reply.Status; Json = $json }
}

# Remember anything a step created, so it can be removed even when it should have been refused.
function Add-Created($Result, [System.Collections.Generic.List[string]]$List, [string]$Prefix) {
    if ($Result.Status -ge 200 -and $Result.Status -lt 300 -and $Result.Json.id) {
        $List.Add("$Prefix$($Result.Json.id)")
        return "$($Result.Json.id)"
    }
}

Set-Content -LiteralPath $outFile -Value "# Evidence for DEF-003 and DEF-004`n`nSite: $BaseUrl  `nRun: $(Get-Date -Format 'yyyy-MM-dd HH:mm zzz')"

try {
    $bad = Invoke-Step 'DEF-003: create template with empty body' POST $templates '{}'
    $null = Add-Created $bad $madeTemplates "$templates/"

    $template = @{
        title             = "QA evidence template $(Get-Date -Format yyyyMMddHHmmss)"
        dialogInitiator   = 'Client'
        systemPrompt      = 'You are a test assistant created by a QA evidence script.'
        completionMessage = 'Thank you, the test conversation is complete.'
    } | ConvertTo-Json
    $made = Invoke-Step 'Setup: create a valid template' POST $templates $template
    $templateId = Add-Created $made $madeTemplates "$templates/"
    if (-not $templateId) { throw 'Could not create the test template, so the remaining steps were not run.' }
    $one = "$templates/$templateId"
    $links = "$one/links"

    $null = Invoke-Step 'DEF-003: update template with empty body' PUT $one '{}'

    # DEF-004, part 1: what does a link made from an empty body look like?
    $empty = Invoke-Step 'DEF-004: create link with empty body' POST $links '{}'
    $emptyId = Add-Created $empty $madeLinks "$links/"
    if ($emptyId) { $null = Invoke-Step 'DEF-004: read the link made from the empty body' GET "$links/$emptyId" }

    # DEF-004, part 2: does an empty update remove a password or an open limit?
    $protected = @{
        identifierType    = 'Random'
        usageMode         = 'Reusable'
        displayName       = 'QA evidence protected link'
        openLimit         = 5
        passwordProtected = $true
        password          = "Qa!$([guid]::NewGuid().ToString('N').Substring(0, 16))"
    } | ConvertTo-Json
    $link = Invoke-Step 'Setup: create a link with a password and an open limit' POST $links $protected
    $linkId = Add-Created $link $madeLinks "$links/"
    if ($linkId) {
        $before = Invoke-Step 'DEF-004: read the protected link before the empty update' GET "$links/$linkId"
        $null = Invoke-Step 'DEF-004: update the protected link with empty body' PUT "$links/$linkId" '{}'
        $after = Invoke-Step 'DEF-004: read the protected link after the empty update' GET "$links/$linkId"

        Add-Line "`n## Changes made by the empty update`n"
        if ($before.Status -eq 200 -and $after.Status -eq 200) {
            $names = @($before.Json.PSObject.Properties.Name) + @($after.Json.PSObject.Properties.Name) | Sort-Object -Unique
            $changes = foreach ($name in $names) {
                $old = Protect-Text "$(ConvertTo-Json -InputObject $before.Json.$name -Compress -Depth 10)"
                $new = Protect-Text "$(ConvertTo-Json -InputObject $after.Json.$name -Compress -Depth 10)"
                if ($old -cne $new) { "| ``$name`` | ``$old`` | ``$new`` |" }
            }
            if ($changes) { Add-Line "| Field | Before | After |`n|---|---|---|`n$($changes -join "`n")" }
            else { Add-Line 'No field in the response changed.' }
        }
        else { Add-Line 'Not compared: the link could not be read both times.' }
    }
}
finally {
    Add-Line "`n## Cleanup`n"
    $targets = @($madeLinks) + @($madeTemplates)   # links first
    foreach ($target in $targets) {
        $path = $target.Substring($BaseUrl.Length)
        try {
            $status = (Send-Request DELETE $target $null).Status
        }
        catch { $status = 'request failed' }
        $note = if ($status -is [int] -and $status -lt 300) { 'deleted' } else { 'NOT deleted, remove it in the Portal' }
        Add-Line "- ``DELETE $path``: $status, $note"
        Write-Host ('{0,3}  cleanup: {1} ({2})' -f $status, $path, $note)
    }
    Write-Host "Saved: $outFile"
}
