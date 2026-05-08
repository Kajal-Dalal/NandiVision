using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Identity;
using Microsoft.AspNetCore.Mvc;
using NandiVision.Models;
using NandiVision.Services;

namespace NandiVision.Controllers
{
    [Authorize]
    public class ReportsController : Controller
    {
        private readonly IReportingService _reportingService;
        private readonly UserManager<ApplicationUser> _userManager;
        private readonly ILogger<ReportsController> _logger;

        public ReportsController(
            IReportingService reportingService,
            UserManager<ApplicationUser> userManager,
            ILogger<ReportsController> logger)
        {
            _reportingService = reportingService;
            _userManager = userManager;
            _logger = logger;
        }

        [HttpGet]
        public IActionResult Index()
        {
            return View();
        }

        [HttpGet]
        [Authorize(Roles = "Admin")]
        public async Task<IActionResult> SystemReport()
        {
            try
            {
                var report = await _reportingService.GenerateSystemReportAsync();
                return View(report);
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error generating system report");
                TempData["Error"] = "Failed to generate system report.";
                return RedirectToAction("Index");
            }
        }

        [HttpGet]
        public async Task<IActionResult> UserReport()
        {
            try
            {
                var user = await _userManager.GetUserAsync(User);
                var report = await _reportingService.GenerateUserReportAsync(user!.Id);
                return View(report);
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error generating user report");
                TempData["Error"] = "Failed to generate your report.";
                return RedirectToAction("Index");
            }
        }

        [HttpGet]
        public async Task<IActionResult> ExportUserReport(string format = "json")
        {
            try
            {
                var user = await _userManager.GetUserAsync(User);
                var report = await _reportingService.GenerateUserReportAsync(user!.Id);

                byte[] fileContent;
                string contentType;
                string fileName;

                switch (format.ToLower())
                {
                    case "pdf":
                        fileContent = await _reportingService.ExportToPdfAsync(report, "User Report");
                        contentType = "application/pdf";
                        fileName = $"user-report-{DateTime.UtcNow:yyyyMMdd}.pdf";
                        break;
                    
                    case "csv":
                        var csvData = report.RecentPredictions.Select(p => new
                        {
                            p.Breed,
                            p.Confidence,
                            CreatedAt = p.CreatedAt.ToString("yyyy-MM-dd HH:mm:ss"),
                            p.ImagePath
                        });
                        var headers = new[] { "Breed", "Confidence", "Created At", "Image Path" };
                        fileContent = await _reportingService.ExportToCsvAsync(csvData, headers);
                        contentType = "text/csv";
                        fileName = $"user-predictions-{DateTime.UtcNow:yyyyMMdd}.csv";
                        break;
                    
                    default: // json
                        fileContent = await _reportingService.ExportToPdfAsync(report, "User Report");
                        contentType = "application/json";
                        fileName = $"user-report-{DateTime.UtcNow:yyyyMMdd}.json";
                        break;
                }

                return File(fileContent, contentType, fileName);
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error exporting user report");
                TempData["Error"] = "Failed to export report.";
                return RedirectToAction("UserReport");
            }
        }

        [HttpGet]
        [Authorize(Roles = "Admin")]
        public async Task<IActionResult> ExportSystemReport(string format = "json")
        {
            try
            {
                var report = await _reportingService.GenerateSystemReportAsync();

                byte[] fileContent;
                string contentType;
                string fileName;

                switch (format.ToLower())
                {
                    case "pdf":
                        fileContent = await _reportingService.ExportToPdfAsync(report, "System Report");
                        contentType = "application/pdf";
                        fileName = $"system-report-{DateTime.UtcNow:yyyyMMdd}.pdf";
                        break;
                    
                    case "csv":
                        var csvData = report.DailyUsage.Select(d => new
                        {
                            Date = d.Date.ToString("yyyy-MM-dd"),
                            d.PredictionCount,
                            d.ActiveUsers,
                            d.AverageConfidence
                        });
                        var headers = new[] { "Date", "Predictions", "Active Users", "Avg Confidence" };
                        fileContent = await _reportingService.ExportToCsvAsync(csvData, headers);
                        contentType = "text/csv";
                        fileName = $"system-usage-{DateTime.UtcNow:yyyyMMdd}.csv";
                        break;
                    
                    default: // json
                        fileContent = await _reportingService.ExportToPdfAsync(report, "System Report");
                        contentType = "application/json";
                        fileName = $"system-report-{DateTime.UtcNow:yyyyMMdd}.json";
                        break;
                }

                return File(fileContent, contentType, fileName);
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error exporting system report");
                TempData["Error"] = "Failed to export system report.";
                return RedirectToAction("SystemReport");
            }
        }

        [HttpGet]
        [Authorize(Roles = "Admin")]
        public async Task<JsonResult> GetPerformanceMetrics(int days = 30)
        {
            try
            {
                var endDate = DateTime.UtcNow;
                var startDate = endDate.AddDays(-days);
                var metrics = await _reportingService.GetPerformanceMetricsAsync(startDate, endDate);
                
                return Json(metrics);
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error getting performance metrics");
                return Json(new { error = "Failed to load performance metrics" });
            }
        }

        [HttpGet]
        public async Task<JsonResult> GetTrendAnalysis(int days = 30)
        {
            try
            {
                var trends = await _reportingService.GetTrendAnalysisAsync(days);
                return Json(trends);
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error getting trend analysis");
                return Json(new { error = "Failed to load trend analysis" });
            }
        }
    }
}