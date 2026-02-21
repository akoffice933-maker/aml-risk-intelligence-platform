# Test ChainAbuse API with provided key
Write-Host "=== ChainAbuse API Test ===" -ForegroundColor Cyan
Write-Host ""

# Load key from .env
if (Test-Path ".env") {
    $envContent = Get-Content ".env"
    $chainAbuseLine = $envContent | Select-String -Pattern "^CHAINABUSE_API_KEY="
    if ($chainAbuseLine) {
        $key = ($chainAbuseLine.Line -split '=')[1].Trim()
        Write-Host "Key loaded from .env: $($key.Substring(0, [Math]::Min(20, $key.Length)))..." -ForegroundColor Gray
    } else {
        Write-Host "CHAINABUSE_API_KEY not found in .env" -ForegroundColor Red
        exit 1
    }
} else {
    Write-Host ".env file not found" -ForegroundColor Red
    exit 1
}

Write-Host ""

# Test endpoint 1: /v1/scams
Write-Host "Test 1: https://api.chainabuse.com/v1/scams?limit=1" -ForegroundColor Yellow
try {
    $headers = @{ "Authorization" = "Bearer $key" }
    $response = Invoke-WebRequest -Uri "https://api.chainabuse.com/v1/scams?limit=1" -Headers $headers -TimeoutSec 10 -UseBasicParsing
    Write-Host "  Status: $($response.StatusCode) - SUCCESS!" -ForegroundColor Green
    Write-Host "  Response length: $($response.Content.Length) bytes" -ForegroundColor Gray
    $json = $response.Content | ConvertFrom-Json
    Write-Host "  Response preview: $($json | ConvertTo-Json -Depth 2 -Compress)" -ForegroundColor Gray
} catch {
    Write-Host "  ERROR: $($_.Exception.Message)" -ForegroundColor Red
    if ($_.Exception.Response) {
        $code = $_.Exception.Response.StatusCode.value__
        Write-Host "  HTTP Code: $code" -ForegroundColor Yellow
        
        try {
            $stream = $_.Exception.Response.GetResponseStream()
            $reader = New-Object System.IO.StreamReader($stream)
            $responseBody = $reader.ReadToEnd()
            $reader.Close()
            $stream.Close()
            Write-Host "  Response body: $responseBody" -ForegroundColor Gray
        } catch {
            Write-Host "  Could not read response body" -ForegroundColor Gray
        }
        
        if ($code -eq 401) {
            Write-Host "  TIP: Unauthorized - check if key is correct" -ForegroundColor Yellow
        } elseif ($code -eq 403) {
            Write-Host "  TIP: Forbidden - check key permissions on ChainAbuse dashboard" -ForegroundColor Yellow
        }
    }
}

Write-Host ""

# Test endpoint 2: /v0/reports (alternative)
$testAddress = "TNDzfERDpxLDS2w1q6yaFC7pzqaSQ3Bg3r"
Write-Host "Test 2: https://api.chainabuse.com/v0/reports?address=$testAddress" -ForegroundColor Yellow
try {
    $headers = @{ "Authorization" = "Bearer $key" }
    $response = Invoke-WebRequest -Uri "https://api.chainabuse.com/v0/reports?address=$testAddress" -Headers $headers -TimeoutSec 10 -UseBasicParsing
    Write-Host "  Status: $($response.StatusCode) - SUCCESS!" -ForegroundColor Green
    Write-Host "  Response length: $($response.Content.Length) bytes" -ForegroundColor Gray
} catch {
    Write-Host "  ERROR: $($_.Exception.Message)" -ForegroundColor Red
    if ($_.Exception.Response) {
        $code = $_.Exception.Response.StatusCode.value__
        Write-Host "  HTTP Code: $code" -ForegroundColor Yellow
    }
}

Write-Host ""
Write-Host "=== Test Complete ===" -ForegroundColor Cyan
