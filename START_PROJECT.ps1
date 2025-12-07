# Autonomous Data Quality Engine - Startup Script
# This script starts all services in the correct order

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Autonomous Data Quality Engine" -ForegroundColor Cyan
Write-Host "Starting All Services..." -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if services are already running
Write-Host "Checking existing services..." -ForegroundColor Yellow

$mlRunning = $false
$dashboardRunning = $false

try {
    $mlHealth = Invoke-RestMethod -Uri "http://localhost:8081/health" -Method Get -ErrorAction SilentlyContinue
    if ($mlHealth.status -eq "healthy") {
        Write-Host "[OK] ML Service already running on port 8081" -ForegroundColor Green
        $mlRunning = $true
    }
}
catch {
    Write-Host "[  ] ML Service not running" -ForegroundColor Gray
}

try {
    $dashResponse = Invoke-WebRequest -Uri "http://localhost:3001" -Method Get -ErrorAction SilentlyContinue
    if ($dashResponse.StatusCode -eq 200) {
        Write-Host "[OK] Dashboard already running on port 3001" -ForegroundColor Green
        $dashboardRunning = $true
    }
}
catch {
    Write-Host "[  ] Dashboard not running" -ForegroundColor Gray
}

Write-Host ""

# Start ML Service if not running
if (-not $mlRunning) {
    Write-Host "Starting ML Anomaly Detection Service..." -ForegroundColor Yellow
    Start-Process python -ArgumentList "main.py" -WorkingDirectory "services\ml-service" -WindowStyle Hidden
    Write-Host "Waiting for ML service to start..." -ForegroundColor Gray
    Start-Sleep -Seconds 5
    
    try {
        $mlHealth = Invoke-RestMethod -Uri "http://localhost:8081/health" -Method Get
        Write-Host "[OK] ML Service started successfully!" -ForegroundColor Green
        Write-Host "    Models loaded:" -ForegroundColor Gray
        Write-Host "    - Statistical: $($mlHealth.models_loaded.statistical)" -ForegroundColor Gray
        Write-Host "    - Isolation Forest: $($mlHealth.models_loaded.isolation_forest)" -ForegroundColor Gray
        Write-Host "    - Drift Detector: $($mlHealth.models_loaded.drift_detector)" -ForegroundColor Gray
    }
    catch {
        Write-Host "[WARN] ML Service may still be starting..." -ForegroundColor Yellow
    }
}

Write-Host ""

# Start Dashboard if not running
if (-not $dashboardRunning) {
    Write-Host "Starting React Dashboard..." -ForegroundColor Yellow
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd services\dashboard-service; npm run dev" -WindowStyle Normal
    Write-Host "Waiting for dashboard to start..." -ForegroundColor Gray
    Start-Sleep -Seconds 8
    
    try {
        $dashResponse = Invoke-WebRequest -Uri "http://localhost:3001" -Method Get
        Write-Host "[OK] Dashboard started successfully!" -ForegroundColor Green
    }
    catch {
        Write-Host "[WARN] Dashboard may still be starting..." -ForegroundColor Yellow
    }
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "All Services Running!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Access Points:" -ForegroundColor White
Write-Host "  Dashboard:    http://localhost:3001" -ForegroundColor Cyan
Write-Host "  ML Service:   http://localhost:8081" -ForegroundColor Cyan
Write-Host "  ML Health:    http://localhost:8081/health" -ForegroundColor Cyan
Write-Host "  Anomalies:    http://localhost:3001/anomalies" -ForegroundColor Cyan
Write-Host ""
Write-Host "Features Available:" -ForegroundColor White
Write-Host "  - Real-time anomaly detection" -ForegroundColor Gray
Write-Host "  - CSV file upload and analysis" -ForegroundColor Gray
Write-Host "  - Statistical + Isolation Forest + Ensemble methods" -ForegroundColor Gray
Write-Host "  - Interactive dashboard with live ML service status" -ForegroundColor Gray
Write-Host ""
Write-Host "Press Ctrl+C to stop monitoring..." -ForegroundColor Yellow
Write-Host ""

# Open browser
Start-Sleep -Seconds 2
Start-Process "http://localhost:3001"

# Keep script running
while ($true) {
    Start-Sleep -Seconds 30
    
    # Check service health
    try {
        $mlHealth = Invoke-RestMethod -Uri "http://localhost:8081/health" -Method Get -ErrorAction SilentlyContinue
        $timestamp = Get-Date -Format "HH:mm:ss"
        Write-Host "[$timestamp] Services healthy - ML: $($mlHealth.status)" -ForegroundColor Green
    }
    catch {
        $timestamp = Get-Date -Format "HH:mm:ss"
        Write-Host "[$timestamp] Warning: ML service not responding" -ForegroundColor Yellow
    }
}
