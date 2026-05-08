using Microsoft.AspNetCore.Identity;
using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Sqlite;
using NandiVision.Data;
using NandiVision.Models;
using NandiVision.Services;
using NandiVision.Repositories;
using NandiVision.Hubs;

var builder = WebApplication.CreateBuilder(args);

// Add services to the container.
builder.Services.AddControllersWithViews();

// Add SignalR
builder.Services.AddSignalR();

// Add Entity Framework - use SQLite for local development (no SQL Server required)
builder.Services.AddDbContext<ApplicationDbContext>(options =>
    options.UseSqlite("Data Source=nandivision.db"));

// Add Identity
builder.Services.AddIdentity<ApplicationUser, IdentityRole>(options =>
{
    // Password settings
    options.Password.RequireDigit = true;
    options.Password.RequireLowercase = true;
    options.Password.RequireNonAlphanumeric = false;
    options.Password.RequireUppercase = true;
    options.Password.RequiredLength = 6;
    
    // User settings
    options.User.RequireUniqueEmail = true;
})
.AddEntityFrameworkStores<ApplicationDbContext>()
.AddDefaultTokenProviders();

// Configure Identity cookie settings
builder.Services.ConfigureApplicationCookie(options =>
{
    options.LoginPath = "/Account/Login";
    options.LogoutPath = "/Account/Logout";
    options.AccessDeniedPath = "/Account/AccessDenied";
});

// Add custom services
// API Health Service
builder.Services.AddHttpClient<IApiHealthService, ApiHealthService>();

// Prediction Service - Use hybrid service for automatic fallback
builder.Services.AddHttpClient<IPredictionService, HybridPredictionService>();

// File Service
builder.Services.AddScoped<IFileService, FileService>();

// Add repositories
builder.Services.AddScoped<IBreedPredictionRepository, BreedPredictionRepository>();
builder.Services.AddScoped<IBreedInfoRepository, BreedInfoRepository>();

// Add reporting service
builder.Services.AddScoped<IReportingService, ReportingService>();

// Add dashboard notification service
builder.Services.AddScoped<IDashboardNotificationService, DashboardNotificationService>();

var app = builder.Build();

// Seed the database
using (var scope = app.Services.CreateScope())
{
    await DbSeeder.SeedAsync(scope.ServiceProvider);
}

// Configure the HTTP request pipeline.
if (!app.Environment.IsDevelopment())
{
    app.UseExceptionHandler("/Home/Error");
    // The default HSTS value is 30 days. You may want to change this for production scenarios, see https://aka.ms/aspnetcore-hsts.
    app.UseHsts();
}

app.UseHttpsRedirection();
app.UseStaticFiles();

app.UseRouting();

app.UseAuthentication();
app.UseAuthorization();

app.MapControllerRoute(
    name: "default",
    pattern: "{controller=Home}/{action=Index}/{id?}");

// Map SignalR hub
app.MapHub<DashboardHub>("/dashboardHub");

app.Run();
