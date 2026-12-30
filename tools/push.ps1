# Auto-detect Windows system proxy and run git push.
# Works after switching VPN / changing local proxy port; no hardcoded port.
param([Parameter(ValueFromRemainingArguments = $true)] [string[]]$GitArgs)

$ErrorActionPreference = 'Stop'
$repo = Split-Path -Parent $PSScriptRoot
$git = 'C:\Program Files\Git\cmd\git.exe'
if (-not (Test-Path -LiteralPath $git)) { $git = 'git' }

$proxyUrl = $null
try {
    $inet = Get-ItemProperty -Path 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Internet Settings' -ErrorAction Stop
    if ($inet.ProxyEnable -eq 1 -and $inet.ProxyServer) {
        $server = [string]$inet.ProxyServer
        # Examples: "127.0.0.1:7890" or "http=127.0.0.1:7890;https=127.0.0.1:7890"
        if ($server -match '=') {
            $pairs = @{}
            foreach ($part in $server.Split(';')) {
                if ($part -match '^\s*([^=]+)=(.+)\s*$') { $pairs[$Matches[1].Trim().ToLower()] = $Matches[2].Trim() }
            }
            $server = if ($pairs.ContainsKey('https')) { $pairs['https'] } elseif ($pairs.ContainsKey('http')) { $pairs['http'] } else { $null }
        }
        if ($server) {
            if ($server -notmatch '^[a-zA-Z]+://') { $server = 'http://' + $server }
            $proxyUrl = $server
        }
    }
} catch { $proxyUrl = $null }

if (-not $GitArgs -or $GitArgs.Count -eq 0) { $GitArgs = @('push') }

if ($proxyUrl) {
    Write-Host ("Proxy: " + $proxyUrl)
    & $git -C $repo -c "http.proxy=$proxyUrl" @GitArgs
} else {
    Write-Host 'Proxy: none (direct)'
    & $git -C $repo @GitArgs
}
exit $LASTEXITCODE
