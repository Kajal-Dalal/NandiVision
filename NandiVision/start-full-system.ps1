# NandiVision Full System Startup Script
Write-Host "🐄 NandiVision AI - Full System Startup" -ForegroundColor Green
Write-Host "=======================================" -ForegroundColor Green

# Function to start process in new window
function Start-ProcessInNewWindow {
    param(
        [string]$FilePath,
        [string]$ArgumentList,
        [string]$WorkingDirectory,
        [string]$WindowTitle
    )
    
    $processInfo = New-Object System.Diagnostics.ProcessStartInfo
    $processInfo.FileName = "powershell.exe"
    $processInfo.Arguments = "-NoExit -Command `"& '$FilePath' $ArgumentList`""
    $processInfo.WorkingDirectory = $WorkingDirectory
    $processInfo.WindowStyle = [System.Diagnostics.ProcessWindowStyle]::Normal
    
    $process = New-Object System.Diagnostics.Process
    $process.StartInfo = $processInfo
    $process.Start()
    
    return $process
}

Write-Host "🔍 Checking prerequisites..." -ForegroundColor Yellow

# Check Python
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ Python: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Python not found!" -ForegroundColor Red
    $pythonMissing = $true
}

# Check .NET
try {
    $dotnetVersion = dotnet --version 2>&1
    Write-Host "✅ .NET: $dotnetVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ .NET not found!" -ForegroundColor Red
    $dotnetMissing = $true
}

if ($pythonMissing -or $dotnetMissing) {
    Write-Host ""
    Write-Host "❌ Missing prerequisites. Please install:" -ForegroundColor Red
    if ($pythonMissing) { Write-Host "   • Python 3.8+: https://www.python.org/downloads/" -ForegroundColor Yellow }
    if ($dotnetMissing) { Write-Host "   • .NET 8+: https://dotnet.microsoft.com/download" -ForegroundColor Yellow }
    exit 1
}

Write-Host ""
Write-Host "🚀 Starting AI API server..." -ForegroundColor Green
$aiApiProcess = Start-ProcessInNewWindow -FilePath ".\start-ai-api.ps1" -WorkingDirectory $PWD -WindowTitle "NandiVision AI API"

Write-Host "⏳ Waiting for AI API to start..." -ForegroundColor Yellow
Start-Sleep -Seconds 10

Write-Host "🌐 Starting web application..." -ForegroundColor Green
$webAppProcess = Start-ProcessInNewWindow -FilePath ".\start-webapp.ps1" -WorkingDirectory $PWD -WindowTitle "NandiVision Web App"

Write-Host ""
Write-Host "✅ System startup complete!" -ForegroundColor Green
Write-Host ""
Write-Host "📍 Services running:" -ForegroundColor Cyan
Write-Host "   • AI API:     http://localhost:8000" -ForegroundColor White
Write-Host "   • Web App:    https://localhost:5001" -ForegroundColor White
Write-Host "   • API Docs:   http://localhost:8000/docs" -ForegroundColor White
Write-Host ""
Write-Host "🔑 Default admin login:" -ForegroundColor Cyan
Write-Host "   • Email:      admin@nandivision.com" -ForegroundColor White
Write-Host "   • Password:   Admin@123" -ForegroundColor White
Write-Host ""
Write-Host "💡 Tips:" -ForegroundColor Yellow
Write-Host "   • Check AI API status in Admin Dashboard" -ForegroundColor White
Write-Host "   • Upload test images to verify functionality" -ForegroundColor White
Write-Host "   • Monitor logs in the separate windows" -ForegroundColor White
Write-Host ""
Write-Host "Press any key to stop all services..." -ForegroundColor Red
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")

Write-Host ""
Write-Host "🛑 Stopping services..." -ForegroundColor Yellow

try {
    if ($aiApiProcess -and !$aiApiProcess.HasExited) {
        $aiApiProcess.Kill()
        Write-Host "✅ AI API stopped" -ForegroundColor Green
    }
} catch {
    Write-Host "⚠️ Could not stop AI API process" -ForegroundColor Yellow
}

try {
    if ($webAppProcess -and !$webAppProcess.HasExited) {
        $webAppProcess.Kill()
        Write-Host "✅ Web App stopped" -ForegroundColor Green
    }
} catch {
    Write-Host "⚠️ Could not stop Web App process" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "👋 NandiVision system stopped. Goodbye!" -ForegroundColor Green