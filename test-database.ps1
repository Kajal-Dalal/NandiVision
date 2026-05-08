# Test Database Connection and Seeding
Write-Host "Testing NandiVision Database..." -ForegroundColor Green

# Check if database exists
Write-Host "Checking database connection..." -ForegroundColor Yellow
dotnet ef database update --dry-run

Write-Host "Database test completed!" -ForegroundColor Green