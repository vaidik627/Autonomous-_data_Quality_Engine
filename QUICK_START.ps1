# Quick Start Demo Script
# Run this to see the Data Quality Engine in action!

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Data Quality Engine - Quick Demo" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check prerequisites
Write-Host "Checking prerequisites..." -ForegroundColor Yellow

$pythonVersion = python --version 2>&1
$nodeVersion = node --version 2>&1

Write-Host "✓ Python: $pythonVersion" -ForegroundColor Green
Write-Host "✓ Node.js: $nodeVersion" -ForegroundColor Green
Write-Host ""

# Ask which service to demo
Write-Host "Which service would you like to demo?" -ForegroundColor Cyan
Write-Host "1. Dashboard (React) - Visual Interface" -ForegroundColor White
Write-Host "2. ML Service (Python) - Anomaly Detection API" -ForegroundColor White
Write-Host "3. Both (Recommended)" -ForegroundColor Green
Write-Host ""

$choice = Read-Host "Enter choice (1-3)"

if ($choice -eq "1" -or $choice -eq "3") {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host "  Starting Dashboard Service" -ForegroundColor Cyan
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host ""
    
    Write-Host "Installing dependencies..." -ForegroundColor Yellow
    cd services\dashboard-service
    npm install
    
    Write-Host ""
    Write-Host "✓ Dependencies installed!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Starting development server..." -ForegroundColor Yellow
    Write-Host "Dashboard will open at: http://localhost:3001" -ForegroundColor Green
    Write-Host ""
    Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Yellow
    Write-Host ""
    
    npm run dev
}

if ($choice -eq "2" -or $choice -eq "3") {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host "  Starting ML Service" -ForegroundColor Cyan
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host ""
    
    Write-Host "Installing Python dependencies..." -ForegroundColor Yellow
    cd ..\..\services\ml-service
    
    # Install minimal dependencies first
    pip install fastapi uvicorn pydantic scikit-learn pandas numpy scipy
    
    Write-Host ""
    Write-Host "✓ Dependencies installed!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Starting ML service..." -ForegroundColor Yellow
    Write-Host "API docs will be at: http://localhost:8081/docs" -ForegroundColor Green
    Write-Host ""
    Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Yellow
    Write-Host ""
    
    python main.py
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Demo Complete!" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
