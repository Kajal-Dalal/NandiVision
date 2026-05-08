using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Identity;
using Microsoft.AspNetCore.Mvc;
using NandiVision.Models;
using NandiVision.Models.ViewModels;
using NandiVision.Repositories;
using NandiVision.Services;

namespace NandiVision.Controllers
{
    [Authorize(Roles = "Admin")]
    public class AdminController : Controller
    {
        private readonly IBreedPredictionRepository _predictionRepository;
        private readonly IBreedInfoRepository _breedInfoRepository;
        private readonly UserManager<ApplicationUser> _userManager;
        private readonly IApiHealthService _apiHealthService;
        private readonly ILogger<AdminController> _logger;

        public AdminController(
            IBreedPredictionRepository predictionRepository,
            IBreedInfoRepository breedInfoRepository,
            UserManager<ApplicationUser> userManager,
            IApiHealthService apiHealthService,
            ILogger<AdminController> logger)
        {
            _predictionRepository = predictionRepository;
            _breedInfoRepository = breedInfoRepository;
            _userManager = userManager;
            _apiHealthService = apiHealthService;
            _logger = logger;
        }

        public async Task<IActionResult> Index()
        {
            var model = new AdminDashboardViewModel
            {
                TotalUsers = _userManager.Users.Count(),
                TotalPredictions = await _predictionRepository.GetTotalCountAsync(),
                TotalBreeds = (await _breedInfoRepository.GetAllAsync()).Count(),
                RecentPredictions = await _predictionRepository.GetRecentPredictionsAsync(10),
                BreedStatistics = await _predictionRepository.GetBreedStatisticsAsync(),
                RecentUsers = _userManager.Users
                    .OrderByDescending(u => u.CreatedAt)
                    .Take(5)
                    .ToList()
            };

            // Calculate average confidence
            var allPredictions = await _predictionRepository.GetAllAsync();
            model.AverageConfidence = allPredictions.Any() 
                ? allPredictions.Average(p => p.ConfidenceScore) 
                : 0;

            // Calculate monthly predictions (last 6 months)
            var sixMonthsAgo = DateTime.UtcNow.AddMonths(-6);
            var monthlyData = allPredictions
                .Where(p => p.CreatedAt >= sixMonthsAgo)
                .GroupBy(p => new { p.CreatedAt.Year, p.CreatedAt.Month })
                .ToDictionary(
                    g => $"{g.Key.Year}-{g.Key.Month:D2}",
                    g => g.Count()
                );

            model.MonthlyPredictions = monthlyData;

            return View(model);
        }

        [HttpGet]
        public async Task<IActionResult> ApiStatus()
        {
            var apiStatus = await _apiHealthService.GetApiStatusAsync();
            var apiVersion = await _apiHealthService.GetApiVersionAsync();

            ViewBag.ApiStatus = apiStatus;
            ViewBag.ApiVersion = apiVersion;

            return View();
        }

        [HttpPost]
        public async Task<IActionResult> TestApiConnection()
        {
            try
            {
                var isHealthy = await _apiHealthService.IsApiHealthyAsync();
                var status = await _apiHealthService.GetApiStatusAsync();

                if (isHealthy)
                {
                    TempData["Message"] = $"AI API is healthy! Response time: {status.ResponseTime.TotalMilliseconds:F0}ms";
                }
                else
                {
                    TempData["Error"] = $"AI API is not responding properly. Status: {status.Status}, Message: {status.Message}";
                }
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error testing API connection");
                TempData["Error"] = "Failed to test API connection: " + ex.Message;
            }

            return RedirectToAction("ApiStatus");
        }

        [HttpGet]
        public async Task<IActionResult> Users()
        {
            var users = _userManager.Users.ToList();
            var userViewModels = new List<UserViewModel>();

            foreach (var user in users)
            {
                var roles = await _userManager.GetRolesAsync(user);
                var predictionCount = await _predictionRepository.GetCountByUserIdAsync(user.Id);

                userViewModels.Add(new UserViewModel
                {
                    Id = user.Id,
                    Name = user.Name ?? "Unknown",
                    Email = user.Email ?? "Unknown",
                    Roles = roles.ToList(),
                    CreatedAt = user.CreatedAt,
                    PredictionCount = predictionCount,
                    EmailConfirmed = user.EmailConfirmed
                });
            }

            return View(userViewModels.OrderByDescending(u => u.CreatedAt));
        }

        [HttpGet]
        public async Task<IActionResult> Predictions()
        {
            var predictions = await _predictionRepository.GetAllAsync();
            return View(predictions.OrderByDescending(p => p.CreatedAt));
        }

        [HttpGet]
        public async Task<IActionResult> Breeds()
        {
            var breeds = await _breedInfoRepository.GetAllAsync();
            return View(breeds);
        }

        [HttpPost]
        [ValidateAntiForgeryToken]
        public async Task<IActionResult> DeletePrediction(int id)
        {
            try
            {
                var prediction = await _predictionRepository.GetByIdAsync(id);
                if (prediction == null)
                {
                    TempData["Error"] = "Prediction not found.";
                    return RedirectToAction("Predictions");
                }

                // Delete the prediction
                await _predictionRepository.DeleteAsync(id);
                
                TempData["Message"] = "Prediction deleted successfully.";
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error deleting prediction {Id}", id);
                TempData["Error"] = "Failed to delete prediction.";
            }

            return RedirectToAction("Predictions");
        }

        [HttpGet]
        public async Task<JsonResult> GetApiStatusJson()
        {
            var status = await _apiHealthService.GetApiStatusAsync();
            return Json(new
            {
                isHealthy = status.IsHealthy,
                status = status.Status,
                message = status.Message,
                modelLoaded = status.ModelLoaded,
                responseTime = status.ResponseTime.TotalMilliseconds,
                lastChecked = status.LastChecked.ToString("yyyy-MM-dd HH:mm:ss")
            });
        }
    }

    public class UserViewModel
    {
        public string Id { get; set; } = string.Empty;
        public string Name { get; set; } = string.Empty;
        public string Email { get; set; } = string.Empty;
        public List<string> Roles { get; set; } = new();
        public DateTime CreatedAt { get; set; }
        public int PredictionCount { get; set; }
        public bool EmailConfirmed { get; set; }
    }
}