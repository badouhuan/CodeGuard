$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
[Console]::InputEncoding = [System.Text.UTF8Encoding]::new($false)
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$body = [Console]::In.ReadToEnd()
$base = $env:THU_API_BASE_URL
if (-not $base) { $base = 'https://api.ithu.tw/v1' }
try {
    $result = Invoke-RestMethod -Method Post -Uri ($base.TrimEnd('/') + '/chat/completions') -Headers @{Authorization=('Bearer ' + $env:THU_API_KEY)} -ContentType 'application/json' -Body $body -TimeoutSec 100
    [Console]::WriteLine(($result | ConvertTo-Json -Depth 50 -Compress))
} catch {
    $status = 0
    if ($_.Exception.Response -and $_.Exception.Response.StatusCode) { $status = [int]$_.Exception.Response.StatusCode }
    [Console]::WriteLine((@{transport_error=$true;http_status=$status;error_type=$_.Exception.GetType().Name} | ConvertTo-Json -Compress))
    exit 1
}

