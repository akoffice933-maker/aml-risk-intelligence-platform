# Simple API Test Script
Write-Host "=== External API Tests ===" -ForegroundColor Cyan
Write-Host ""

$testAddr = "TNDzfERDpxLDS2w1q6yaFC7pzqaSQ3Bg3r"

# Check .env file
Write-Host "Checking .env file..." -ForegroundColor Yellow
if (Test-Path ".env") {
    $envContent = Get-Content ".env"
    $hasChainAbuse = $envContent | Select-String -Pattern "CHAINABUSE_API_KEY"
    $hasDefi = $envContent | Select-String -Pattern "DEFI_API_KEY"
    $hasScorechain = $envContent | Select-String -Pattern "SCORECHAIN_API_KEY"
    
    Write-Host "  CHAINABUSE_API_KEY: $(if ($hasChainAbuse) { 'Found' } else { 'NOT FOUND' })" -ForegroundColor $(if ($hasChainAbuse) { 'Green' } else { 'Red' })
    Write-Host "  DEFI_API_KEY: $(if ($hasDefi) { 'Found' } else { 'NOT FOUND' })" -ForegroundColor $(if ($hasDefi) { 'Green' } else { 'Red' })
    Write-Host "  SCORECHAIN_API_KEY: $(if ($hasScorechain) { 'Found' } else { 'NOT FOUND' })" -ForegroundColor $(if ($hasScorechain) { 'Green' } else { 'Red' })
} else {
    Write-Host "  .env file NOT FOUND" -ForegroundColor Red
}

Write-Host ""

# Test OpenSanctions
Write-Host "1. OpenSanctions API Test" -ForegroundColor Green
Write-Host "   Endpoint: https://api.opensanctions.org/search/default"
try {
    $body = '{"q":"' + $testAddr + '"}'
    $response = Invoke-WebRequest -Uri "https://api.opensanctions.org/search/default" -Method Post -Body $body -ContentType "application/json" -TimeoutSec 5 -UseBasicParsing
    Write-Host "   Status: $($response.StatusCode) - SUCCESS" -ForegroundColor Green
} catch {
    Write-Host "   Status: ERROR - $($_.Exception.Message)" -ForegroundColor Red
    if ($_.Exception.Response) {
        Write-Host "   HTTP Code: $($_.Exception.Response.StatusCode.value__)" -ForegroundColor Yellow
    }
}

Write-Host ""

# Test ChainAbuse (if key exists)
Write-Host "2. ChainAbuse API Test" -ForegroundColor Green
if (Test-Path ".env") {
    $envContent = Get-Content ".env"
    $chainAbuseLine = $envContent | Select-String -Pattern "^CHAINABUSE_API_KEY="
    if ($chainAbuseLine) {
        $key = ($chainAbuseLine.Line -split '=')[1].Trim()
        Write-Host "   Key found: $($key.Substring(0, [Math]::Min(15, $key.Length)))..."
        try {
            $headers = @{ "Authorization" = "Bearer $key" }
            $response = Invoke-WebRequest -Uri "https://api.chainabuse.com/v1/scams?limit=1" -Headers $headers -TimeoutSec 5 -UseBasicParsing
            Write-Host "   Status: $($response.StatusCode) - SUCCESS" -ForegroundColor Green
        } catch {
            Write-Host "   Status: ERROR - $($_.Exception.Message)" -ForegroundColor Red
            if ($_.Exception.Response) {
                $code = $_.Exception.Response.StatusCode.value__
                Write-Host "   HTTP Code: $code" -ForegroundColor Yellow
                if ($code -eq 403) {
                    Write-Host "   TIP: Access forbidden - check key permissions" -ForegroundColor Yellow
                } elseif ($code -eq 401) {
                    Write-Host "   TIP: Unauthorized - check key format" -ForegroundColor Yellow
                }
            }
        }
    } else {
        Write-Host "   CHAINABUSE_API_KEY not found in .env" -ForegroundColor Yellow
    }
} else {
    Write-Host "   .env file not found" -ForegroundColor Red
}

Write-Host ""

# Test De.Fi
Write-Host "3. De.Fi API Test" -ForegroundColor Green
Write-Host "   Endpoint: https://api.defiscan.io/v1/address/risk?address=$testAddr"
try {
    $response = Invoke-WebRequest -Uri "https://api.defiscan.io/v1/address/risk?address=$testAddr" -TimeoutSec 5 -UseBasicParsing
    Write-Host "   Status: $($response.StatusCode) - SUCCESS" -ForegroundColor Green
} catch {
    Write-Host "   Status: ERROR - $($_.Exception.Message)" -ForegroundColor Red
    if ($_.Exception.Response) {
        $code = $_.Exception.Response.StatusCode.value__
        Write-Host "   HTTP Code: $code" -ForegroundColor Yellow
        if ($code -eq 403) {
            Write-Host "   TIP: API key required - register at https://de.fi/" -ForegroundColor Yellow
        }
    }
}

Write-Host ""

Write-Host "=== Test Complete ===" -ForegroundColor Cyan
