using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Identity;
using Microsoft.AspNetCore.Mvc;
using NandiVision.Models;
using NandiVision.Models.ViewModels;
using NandiVision.Repositories;
using NandiVision.Services;

namespace NandiVision.Controllers
{
    [Authorize]
    public class DashboardController : Controller
    {
        private readonly IBreedPredictionRepository _predictionRepository;
        private readonly IBreedInfoRepository _breedInfoRepository;
        private readonly UserManager<ApplicationUser> _userManager;
        private readonly IApiHealthService _apiHealthService;
        private readonly ILogger<DashboardController> _logger;

        public DashboardController(
            IBreedPredictionRepository predictionRepository,
            IBreedInfoRepository breedInfoRepository,
            UserManager<ApplicationUser> userManager,
            IApiHealthService apiHealthService,
            ILogger<DashboardController> logger)
        {
            _predictionRepository = predictionRepository;
            _breedInfoRepository = breedInfoRepository;
            _userManager = userManager;
            _apiHealthService = apiHealthService;
            _logger = logger;
        }

        public async Task<IActionResult> Index()
        {
            var user = await _userManager.GetUserAsync(User);
            var isAdmin = User.IsInRole("Admin");

            var model = new DashboardViewModel
            {
                IsAdmin = isAdmin
            };

            if (isAdmin)
            {
                // Admin dashboard data
                model.TotalPredictions = await _predictionRepository.GetTotalCountAsync();
                model.TotalUsers = _userManager.Users.Count();
                model.RecentPredictions = await _predictionRepository.GetRecentPredictionsAsync(10);
            }
            else
            {
                // User dashboard data
                model.UserPredictions = await _predictionRepository.GetCountByUserIdAsync(user!.Id);
                model.RecentPredictions = await _predictionRepository.GetByUserIdAsync(user.Id);
            }

            // Common data
            model.BreedStatistics = await _predictionRepository.GetBreedStatisticsAsync();
            
            // Calculate average confidence
            var userPredictions = isAdmin 
                ? await _predictionRepository.GetAllAsync()
                : await _predictionRepository.GetByUserIdAsync(user!.Id);
            
            model.AverageConfidence = userPredictions.Any() 
                ? userPredictions.Average(p => p.ConfidenceScore) 
                : 0;

            // Most predicted breed
            if (model.BreedStatistics.Any())
            {
                model.MostPredictedBreed = model.BreedStatistics
                    .OrderByDescending(b => b.Value)
                    .First().Key;
            }

            return View(model);
        }

        [HttpGet]
        public async Task<IActionResult> Analytics()
        {
            var user = await _userManager.GetUserAsync(User);
            var isAdmin = User.IsInRole("Admin");

            var predictions = isAdmin 
                ? await _predictionRepository.GetAllAsync()
                : await _predictionRepository.GetByUserIdAsync(user!.Id);

            var model = new AnalyticsViewModel
            {
                IsAdmin = isAdmin,
                TotalPredictions = predictions.Count(),
                Predictions = predictions.ToList()
            };

            // Calculate analytics
            model.CalculateAnalytics();

            return View(model);
        }

        [HttpGet]
        public async Task<JsonResult> GetChartData(string chartType, int days = 30)
        {
            var user = await _userManager.GetUserAsync(User);
            var isAdmin = User.IsInRole("Admin");

            var startDate = DateTime.UtcNow.AddDays(-days);
            var predictions = isAdmin 
                ? (await _predictionRepository.GetAllAsync()).Where(p => p.CreatedAt >= startDate)
                : (await _predictionRepository.GetByUserIdAsync(user!.Id)).Where(p => p.CreatedAt >= startDate);

            switch (chartType.ToLower())
            {
                case "daily":
                    return Json(GetDailyPredictions(predictions, days));
                
                case "breeds":
                    return Json(GetBreedDistribution(predictions));
                
                case "confidence":
                    return Json(GetConfidenceDistribution(predictions));
                
                case "hourly":
                    return Json(GetHourlyPredictions(predictions));
                
                default:
                    return Json(new { error = "Invalid chart type" });
            }
        }

        [HttpGet]
        public async Task<JsonResult> GetSystemStats()
        {
            var user = await _userManager.GetUserAsync(User);
            var isAdmin = User.IsInRole("Admin");

            var stats = new
            {
                totalPredictions = isAdmin 
                    ? await _predictionRepository.GetTotalCountAsync()
                    : await _predictionRepository.GetCountByUserIdAsync(user!.Id),
                totalUsers = isAdmin ? _userManager.Users.Count() : 1,
                apiStatus = await _apiHealthService.IsApiHealthyAsync(),
                supportedBreeds = (await _breedInfoRepository.GetAllAsync()).Count(),
                lastUpdate = DateTime.UtcNow.ToString("yyyy-MM-dd HH:mm:ss")
            };

            return Json(stats);
        }

        [HttpGet]
        public async Task<JsonResult> GetRecentActivity(int count = 5)
        {
            var user = await _userManager.GetUserAsync(User);
            var isAdmin = User.IsInRole("Admin");

            var predictions = isAdmin 
                ? await _predictionRepository.GetRecentPredictionsAsync(count)
                : (await _predictionRepository.GetByUserIdAsync(user!.Id)).Take(count);

            var activities = predictions.Select(p => new
            {
                id = p.Id,
                breed = p.PredictedBreed,
                confidence = p.ConfidenceScore,
                user = isAdmin ? (p.User?.Name ?? "Unknown") : "You",
                timestamp = p.CreatedAt.ToString("MMM dd, HH:mm"),
                imagePath = p.ImagePath
            });

            return Json(activities);
        }

        private object GetDailyPredictions(IEnumerable<BreedPrediction> predictions, int days)
        {
            var dailyData = new List<object>();
            var startDate = DateTime.UtcNow.AddDays(-days).Date;

            for (int i = 0; i < days; i++)
            {
                var date = startDate.AddDays(i);
                var count = predictions.Count(p => p.CreatedAt.Date == date);
                
                dailyData.Add(new
                {
                    date = date.ToString("MMM dd"),
                    count = count,
                    fullDate = date.ToString("yyyy-MM-dd")
                });
            }

            return new
            {
                labels = dailyData.Select(d => ((dynamic)d).date).ToArray(),
                data = dailyData.Select(d => ((dynamic)d).count).ToArray(),
                title = $"Daily Predictions (Last {days} days)"
            };
        }

        private object GetBreedDistribution(IEnumerable<BreedPrediction> predictions)
        {
            var breedCounts = predictions
                .GroupBy(p => p.PredictedBreed)
                .Select(g => new { breed = g.Key, count = g.Count() })
                .OrderByDescending(b => b.count)
                .Take(10)
                .ToList();

            return new
            {
                labels = breedCounts.Select(b => b.breed).ToArray(),
                data = breedCounts.Select(b => b.count).ToArray(),
                title = "Breed Distribution"
            };
        }

        private object GetConfidenceDistribution(IEnumerable<BreedPrediction> predictions)
        {
            var confidenceRanges = new[]
            {
                new { label = "90-100%", min = 90m, max = 100m },
                new { label = "80-89%", min = 80m, max = 89.99m },
                new { label = "70-79%", min = 70m, max = 79.99m },
                new { label = "60-69%", min = 60m, max = 69.99m },
                new { label = "Below 60%", min = 0m, max = 59.99m }
            };

            var distribution = confidenceRanges.Select(range => new
            {
                label = range.label,
                count = predictions.Count(p => p.ConfidenceScore >= range.min && p.ConfidenceScore <= range.max)
            }).ToList();

            return new
            {
                labels = distribution.Select(d => d.label).ToArray(),
                data = distribution.Select(d => d.count).ToArray(),
                title = "Confidence Score Distribution"
            };
        }

        private object GetHourlyPredictions(IEnumerable<BreedPrediction> predictions)
        {
            var hourlyData = new List<object>();

            for (int hour = 0; hour < 24; hour++)
            {
                var count = predictions.Count(p => p.CreatedAt.Hour == hour);
                hourlyData.Add(new
                {
                    hour = $"{hour:D2}:00",
                    count = count
                });
            }

            return new
            {
                labels = hourlyData.Select(h => ((dynamic)h).hour).ToArray(),
                data = hourlyData.Select(h => ((dynamic)h).count).ToArray(),
                title = "Predictions by Hour of Day"
            };
        }
    }
}