# Test External API Checks
# Testing OpenSanctions, ChainAbuse, De.Fi, Scorechain

Write-Host "Testing External API Checks..." -ForegroundColor Cyan
Write-Host ""

# Load environment variables
if (Test-Path ".env") {
    Get-Content ".env" | ForEach-Object {
        if ($_ -match '^([^#][^=]+)=(.*)$') {
            $name = $matches[1].Trim()
            $value = $matches[2].Trim()
            [Environment]::SetEnvironmentVariable($name, $value, "Process")
        }
    }
}

# Test address
$testAddress = "TNDzfERDpxLDS2w1q6yaFC7pzqaSQ3Bg3r"

Write-Host "Test address: $testAddress" -ForegroundColor Yellow
Write-Host ""

# ============================================
# 1. OpenSanctions
# ============================================
Write-Host "1. OpenSanctions API" -ForegroundColor Green
Write-Host "----------------------------------------"

$opensanctionsEndpoints = @(
    "https://api.opensanctions.org/search/default",
    "https://data.opensanctions.org/datasets/latest/default/search"
)

foreach ($endpoint in $opensanctionsEndpoints) {
    Write-Host "  Testing: $endpoint" -ForegroundColor Gray
    
    try {
        $body = @{q = $testAddress} | ConvertTo-Json
        $response = Invoke-RestMethod -Uri $endpoint -Method Post -Body $body -ContentType "application/json" -TimeoutSec 5 -ErrorAction Stop
        
        Write-Host "  SUCCESS! Endpoint works: $endpoint" -ForegroundColor Green
        break
    }
    catch {
        $statusCode = $_.Exception.Response.StatusCode.value__
        Write-Host "  ERROR $statusCode : $($_.Exception.Message)" -ForegroundColor Red
    }
}

Write-Host ""

# ============================================
# 2. ChainAbuse
# ============================================
Write-Host "2. ChainAbuse API" -ForegroundColor Green
Write-Host "----------------------------------------"

$chainabuseKey = $env:CHAINABUSE_API_KEY

if (-not $chainabuseKey) {
    Write-Host "  WARNING: CHAINABUSE_API_KEY not found in .env" -ForegroundColor Yellow
    Write-Host "  Add to .env: CHAINABUSE_API_KEY=chainabuse_your_key" -ForegroundColor Yellow
}
else {
    Write-Host "  API key found: $($chainabuseKey.Substring(0, [Math]::Min(20, $chainabuseKey.Length)))..." -ForegroundColor Gray
    
    $chainabuseEndpoints = @(
        "https://api.chainabuse.com/v1/scams?limit=1",
        "https://api.chainabuse.com/v0/reports?address=$testAddress"
    )
    
    foreach ($endpoint in $chainabuseEndpoints) {
        Write-Host "  Testing: $endpoint" -ForegroundColor Gray
        
        try {
            $headers = @{
                "Authorization" = "Bearer $chainabuseKey"
            }
            $response = Invoke-RestMethod -Uri $endpoint -Method Get -Headers $headers -TimeoutSec 5 -ErrorAction Stop
            
            Write-Host "  SUCCESS! Endpoint works: $endpoint" -ForegroundColor Green
            break
        }
        catch {
            $statusCode = $_.Exception.Response.StatusCode.value__
            Write-Host "  ERROR $statusCode : $($_.Exception.Message)" -ForegroundColor Red
            
            if ($statusCode -eq 401) {
                Write-Host "  TIP: Wrong API key. Check key format." -ForegroundColor Yellow
            }
            elseif ($statusCode -eq 403) {
                Write-Host "  TIP: Access forbidden. Check key permissions on ChainAbuse dashboard." -ForegroundColor Yellow
            }
        }
    }
}

Write-Host ""

# ============================================
# 3. De.Fi
# ============================================
Write-Host "3. De.Fi API" -ForegroundColor Green
Write-Host "----------------------------------------"

$defiKey = $env:DEFI_API_KEY

$defiEndpoints = @(
    "https://api.defiscan.io/v1/address/risk?address=$testAddress",
    "https://public.defiscan.io/v1/address/risk?address=$testAddress"
)

foreach ($endpoint in $defiEndpoints) {
    Write-Host "  Testing: $endpoint" -ForegroundColor Gray
    
    try {
        $headers = @{}
        if ($defiKey) {
            $headers["Authorization"] = "Bearer $defiKey"
            Write-Host "  Using API key" -ForegroundColor Gray
        }
        else {
            Write-Host "  Trying without API key (public access)" -ForegroundColor Gray
        }
        
        $response = Invoke-RestMethod -Uri $endpoint -Method Get -Headers $headers -TimeoutSec 5 -ErrorAction Stop
        
        Write-Host "  SUCCESS! Endpoint works: $endpoint" -ForegroundColor Green
        break
    }
    catch {
        $statusCode = $_.Exception.Response.StatusCode.value__
        Write-Host "  ERROR $statusCode : $($_.Exception.Message)" -ForegroundColor Red
        
        if ($statusCode -eq 403) {
            Write-Host "  TIP: API key required. Register at https://de.fi/ and get key." -ForegroundColor Yellow
            Write-Host "  Add to .env: DEFI_API_KEY=your_key" -ForegroundColor Yellow
        }
    }
}

Write-Host ""

# ============================================
# 4. Scorechain
# ============================================
Write-Host "4. Scorechain API" -ForegroundColor Green
Write-Host "----------------------------------------"

$scorechainKey = $env:SCORECHAIN_API_KEY

if (-not $scorechainKey) {
    Write-Host "  WARNING: SCORECHAIN_API_KEY not found in .env" -ForegroundColor Yellow
    Write-Host "  Scorechain may work without key or requires registration" -ForegroundColor Yellow
}
else {
    Write-Host "  API key found" -ForegroundColor Gray
}

Write-Host ""

# ============================================
# Summary
# ============================================
Write-Host "Summary" -ForegroundColor Cyan
Write-Host "----------------------------------------"
Write-Host ""
Write-Host "Working APIs: Check results above" -ForegroundColor Green
Write-Host ""
Write-Host "Not working APIs: Check API keys in .env file" -ForegroundColor Red
Write-Host ""
Write-Host "Recommendations:" -ForegroundColor Yellow
Write-Host "  1. Check .env file for all API keys"
Write-Host "  2. For ChainAbuse: check key format (should start with chainabuse_ or ca_)"
Write-Host "  3. For De.Fi: register at https://de.fi/ and get API key"
Write-Host "  4. For OpenSanctions: check current endpoint in documentation"
Write-Host ""
