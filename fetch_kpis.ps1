$j = Get-Content token_resp.json | Out-String | ConvertFrom-Json
$token = $j.access_token
$r = Invoke-RestMethod -Uri 'http://localhost:8000/api/v1/kpis/summary' -Headers @{Authorization = "Bearer $token"}
$r | ConvertTo-Json -Depth 5
