# NandiVision Database Setup Script
Write-Host "Setting up NandiVision Database..." -ForegroundColor Green

# Add migration
Write-Host "Adding initial migration..." -ForegroundColor Yellow
dotnet ef migrations add InitialCreate

# Update database
Write-Host "Updating database..." -ForegroundColor Yellow
dotnet ef database update

Write-Host "Database setup completed!" -ForegroundColor Green
Write-Host "Default admin credentials:" -ForegroundColor Cyan
Write-Host "Email: admin@nandivision.com" -ForegroundColor White
Write-Host "Password: Admin@123" -ForegroundColor White