# NandiVision Web Application Startup Script
Write-Host "🌐 Starting NandiVision Web Application..." -ForegroundColor Green

# Check if .NET is installed
try {
    $dotnetVersion = dotnet --version 2>&1
    Write-Host "✅ .NET found: $dotnetVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ .NET not found. Please install .NET 8 or higher." -ForegroundColor Red
    Write-Host "Download from: https://dotnet.microsoft.com/download" -ForegroundColor Yellow
    exit 1
}

# Restore packages
Write-Host "📦 Restoring NuGet packages..." -ForegroundColor Yellow
dotnet restore

# Build the application
Write-Host "🔨 Building application..." -ForegroundColor Yellow
dotnet build

if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Build failed!" -ForegroundColor Red
    exit 1
}

# Check if database exists and run migrations
Write-Host "🗄️ Setting up database..." -ForegroundColor Yellow
dotnet ef database update

# Start the web application
Write-Host "🚀 Starting web application..." -ForegroundColor Green
Write-Host "📍 Application will be available at:" -ForegroundColor Cyan
Write-Host "   • HTTP:  http://localhost:5000" -ForegroundColor White
Write-Host "   • HTTPS: https://localhost:5001" -ForegroundColor White
Write-Host ""
Write-Host "🔑 Default admin credentials:" -ForegroundColor Cyan
Write-Host "   • Email:    admin@nandivision.com" -ForegroundColor White
Write-Host "   • Password: Admin@123" -ForegroundColor White
Write-Host ""
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host ""

dotnet run