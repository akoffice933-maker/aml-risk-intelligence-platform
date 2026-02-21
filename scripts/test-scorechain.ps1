# Test Scorechain API with provided key
Write-Host "=== Scorechain Sanction List Free API Test ===" -ForegroundColor Cyan
Write-Host ""

# Load key from .env
if (Test-Path ".env") {
    $envContent = Get-Content ".env"
    $scorechainLine = $envContent | Select-String -Pattern "^SCORECHAIN_API_KEY="
    if ($scorechainLine) {
        $key = ($scorechainLine.Line -split '=')[1].Trim()
        Write-Host "Key loaded from .env: $($key.Substring(0, [Math]::Min(20, $key.Length)))..." -ForegroundColor Gray
    } else {
        Write-Host "SCORECHAIN_API_KEY not found in .env" -ForegroundColor Red
        exit 1
    }
} else {
    Write-Host ".env file not found" -ForegroundColor Red
    exit 1
}

Write-Host ""

# Test address
$testAddress = "TNDzfERDpxLDS2w1q6yaFC7pzqaSQ3Bg3r"

# Test endpoint: Sanction List Free API (correct endpoint)
Write-Host "Testing Scorechain Sanction List Free API" -ForegroundColor Yellow
Write-Host "  Endpoint: https://sanctions.api.scorechain.com/v1/addresses/$testAddress" -ForegroundColor Gray
Write-Host "  Header: x-api-key" -ForegroundColor Gray
Write-Host ""

try {
    $headers = @{ "x-api-key" = $key }
    $response = Invoke-WebRequest -Uri "https://sanctions.api.scorechain.com/v1/addresses/$testAddress" -Headers $headers -TimeoutSec 10 -UseBasicParsing
    Write-Host "  Status: $($response.StatusCode) - SUCCESS!" -ForegroundColor Green
    Write-Host "  Response length: $($response.Content.Length) bytes" -ForegroundColor Gray
    Write-Host ""
    
    try {
        $json = $response.Content | ConvertFrom-Json
        Write-Host "  Response:" -ForegroundColor Green
        Write-Host "  $($json | ConvertTo-Json -Depth 3)" -ForegroundColor Gray
        
        if ($json.isSanctioned) {
            Write-Host ""
            Write-Host "  WARNING: Address is SANCTIONED!" -ForegroundColor Red
            Write-Host "  Name: $($json.name)" -ForegroundColor Yellow
            Write-Host "  Sanction Date: $($json.prettySanctionDate)" -ForegroundColor Yellow
            Write-Host "  Blockchain: $($json.blockchain)" -ForegroundColor Yellow
        } else {
            Write-Host ""
            Write-Host "  Address is NOT sanctioned" -ForegroundColor Green
        }
    } catch {
        Write-Host "  Response (text): $($response.Content)" -ForegroundColor Gray
    }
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
            Write-Host ""
            Write-Host "  TIP: Unauthorized - check if key is correct" -ForegroundColor Yellow
            Write-Host "  Verify:" -ForegroundColor Yellow
            Write-Host "    1. Key is for 'Sanction List Free API'" -ForegroundColor Yellow
            Write-Host "    2. Key is active in Scorechain dashboard" -ForegroundColor Yellow
            Write-Host "    3. Using correct endpoint: https://sanctions.api.scorechain.com/v1/addresses/{address}" -ForegroundColor Yellow
            Write-Host "    4. Using correct header: x-api-key (lowercase)" -ForegroundColor Yellow
        } elseif ($code -eq 403) {
            Write-Host "  TIP: Forbidden - check key permissions" -ForegroundColor Yellow
        }
    }
}

Write-Host ""
Write-Host "=== Test Complete ===" -ForegroundColor Cyan
