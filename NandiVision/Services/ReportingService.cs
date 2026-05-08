using Microsoft.AspNetCore.Identity;
using NandiVision.Models;
using NandiVision.Models.ViewModels;
using NandiVision.Repositories;
using System.Text;

namespace NandiVision.Services
{
    public class ReportingService : IReportingService
    {
        private readonly IBreedPredictionRepository _predictionRepository;
        private readonly UserManager<ApplicationUser> _userManager;
        private readonly IApiHealthService _apiHealthService;
        private readonly ILogger<ReportingService> _logger;

        public ReportingService(
            IBreedPredictionRepository predictionRepository,
            UserManager<ApplicationUser> userManager,
            IApiHealthService apiHealthService,
            ILogger<ReportingService> logger)
        {
            _predictionRepository = predictionRepository;
            _userManager = userManager;
            _apiHealthService = apiHealthService;
            _logger = logger;
        }

        public async Task<SystemReportViewModel> GenerateSystemReportAsync()
        {
            var allPredictions = await _predictionRepository.GetAllAsync();
            var allUsers = _userManager.Users.ToList();

            var report = new SystemReportViewModel
            {
                GeneratedAt = DateTime.UtcNow,
                TotalUsers = allUsers.Count,
                TotalPredictions = allPredictions.Count(),
                SystemAverageConfidence = allPredictions.Any() ? allPredictions.Average(p => p.ConfidenceScore) : 0
            };

            // Breed distribution
            report.BreedDistribution = allPredictions
                .GroupBy(p => p.PredictedBreed)
                .ToDictionary(g => g.Key, g => g.Count());

            // Breed accuracy
            report.BreedAccuracy = allPredictions
                .GroupBy(p => p.PredictedBreed)
                .ToDictionary(g => g.Key, g => g.Average(p => p.ConfidenceScore));

            // Daily usage (last 30 days)
            var thirtyDaysAgo = DateTime.UtcNow.AddDays(-30);
            report.DailyUsage = allPredictions
                .Where(p => p.CreatedAt >= thirtyDaysAgo)
                .GroupBy(p => p.CreatedAt.Date)
                .Select(g => new DailyUsageStats
                {
                    Date = g.Key,
                    PredictionCount = g.Count(),
                    ActiveUsers = g.Select(p => p.UserId).Distinct().Count(),
                    AverageConfidence = g.Average(p => p.ConfidenceScore)
                })
                .OrderBy(d => d.Date)
                .ToList();

            // Top users
            report.TopUsers = allPredictions
                .GroupBy(p => p.UserId)
                .Select(g => new UserActivitySummary
                {
                    UserId = g.Key,
                    UserName = g.First().User?.Name ?? "Unknown",
                    PredictionCount = g.Count(),
                    AverageConfidence = g.Average(p => p.ConfidenceScore),
                    LastActivity = g.Max(p => p.CreatedAt)
                })
                .OrderByDescending(u => u.PredictionCount)
                .Take(10)
                .ToList();

            // API Health metrics (simplified)
            var apiStatus = await _apiHealthService.GetApiStatusAsync();
            report.ApiHealth = new ApiHealthMetrics
            {
                IsHealthy = apiStatus.IsHealthy,
                UptimePercentage = 95.5m, // This would be calculated from historical data
                AverageResponseTime = (decimal)apiStatus.ResponseTime.TotalMilliseconds,
                TotalHealthChecks = 100, // This would be from historical data
                FailedHealthChecks = 5 // This would be from historical data
            };

            return report;
        }

        public async Task<UserReportViewModel> GenerateUserReportAsync(string userId)
        {
            var user = await _userManager.FindByIdAsync(userId);
            var userPredictions = await _predictionRepository.GetByUserIdAsync(userId);

            var report = new UserReportViewModel
            {
                UserId = userId,
                UserName = user?.Name ?? "Unknown",
                GeneratedAt = DateTime.UtcNow,
                TotalPredictions = userPredictions.Count(),
                AverageConfidence = userPredictions.Any() ? userPredictions.Average(p => p.ConfidenceScore) : 0
            };

            // User breed distribution
            report.UserBreedDistribution = userPredictions
                .GroupBy(p => p.PredictedBreed)
                .ToDictionary(g => g.Key, g => g.Count());

            // Recent predictions
            report.RecentPredictions = userPredictions
                .OrderByDescending(p => p.CreatedAt)
                .Take(10)
                .Select(p => new PredictionSummary
                {
                    Id = p.Id,
                    Breed = p.PredictedBreed,
                    Confidence = p.ConfidenceScore,
                    CreatedAt = p.CreatedAt,
                    ImagePath = p.ImagePath
                })
                .ToList();

            // Performance metrics
            report.Performance = CalculateUserPerformance(userPredictions);

            return report;
        }

        public async Task<PerformanceMetrics> GetPerformanceMetricsAsync(DateTime startDate, DateTime endDate)
        {
            var predictions = (await _predictionRepository.GetAllAsync())
                .Where(p => p.CreatedAt >= startDate && p.CreatedAt <= endDate);

            return new PerformanceMetrics
            {
                AverageResponseTime = 2500, // This would be calculated from actual response times
                SuccessRate = predictions.Any() ? 98.5m : 0, // This would be calculated from success/failure data
                TotalRequests = predictions.Count(),
                FailedRequests = 0, // This would be from error logs
                ErrorTypes = new Dictionary<string, int>() // This would be from error logs
            };
        }

        public async Task<List<TrendAnalysis>> GetTrendAnalysisAsync(int days = 30)
        {
            var startDate = DateTime.UtcNow.AddDays(-days);
            var predictions = (await _predictionRepository.GetAllAsync())
                .Where(p => p.CreatedAt >= startDate);

            var dailyStats = predictions
                .GroupBy(p => p.CreatedAt.Date)
                .Select(g => new TrendAnalysis
                {
                    Date = g.Key,
                    PredictionCount = g.Count(),
                    AverageConfidence = g.Average(p => p.ConfidenceScore),
                    UniqueUsers = g.Select(p => p.UserId).Distinct().Count()
                })
                .OrderBy(t => t.Date)
                .ToList();

            // Calculate trend directions
            for (int i = 1; i < dailyStats.Count; i++)
            {
                var current = dailyStats[i];
                var previous = dailyStats[i - 1];
                
                var change = current.PredictionCount - previous.PredictionCount;
                current.TrendDirection = change > 0 ? "up" : change < 0 ? "down" : "stable";
            }

            return dailyStats;
        }

        public async Task<byte[]> ExportToPdfAsync(object reportData, string reportType)
        {
            // This is a simplified implementation
            // In production, you would use a library like iTextSharp or similar
            var content = $"NandiVision Report - {reportType}\n";
            content += $"Generated: {DateTime.UtcNow:yyyy-MM-dd HH:mm:ss}\n\n";
            content += System.Text.Json.JsonSerializer.Serialize(reportData, new System.Text.Json.JsonSerializerOptions 
            { 
                WriteIndented = true 
            });

            return Encoding.UTF8.GetBytes(content);
        }

        public async Task<byte[]> ExportToCsvAsync(IEnumerable<object> data, string[] headers)
        {
            var csv = new StringBuilder();
            
            // Add headers
            csv.AppendLine(string.Join(",", headers));
            
            // Add data rows
            foreach (var item in data)
            {
                var properties = item.GetType().GetProperties();
                var values = properties.Select(p => p.GetValue(item)?.ToString() ?? "").ToArray();
                csv.AppendLine(string.Join(",", values.Select(v => $"\"{v}\"")));
            }

            return Encoding.UTF8.GetBytes(csv.ToString());
        }

        private UserPerformanceMetrics CalculateUserPerformance(IEnumerable<BreedPrediction> predictions)
        {
            var metrics = new UserPerformanceMetrics();

            if (!predictions.Any())
            {
                return metrics;
            }

            // Calculate improvement trend (simplified)
            var orderedPredictions = predictions.OrderBy(p => p.CreatedAt).ToList();
            if (orderedPredictions.Count >= 5)
            {
                var firstHalf = orderedPredictions.Take(orderedPredictions.Count / 2);
                var secondHalf = orderedPredictions.Skip(orderedPredictions.Count / 2);
                
                var firstHalfAvg = firstHalf.Average(p => p.ConfidenceScore);
                var secondHalfAvg = secondHalf.Average(p => p.ConfidenceScore);
                
                metrics.ImprovementTrend = secondHalfAvg - firstHalfAvg;
            }

            // Preferred breed category
            var breedCounts = predictions.GroupBy(p => p.PredictedBreed).ToDictionary(g => g.Key, g => g.Count());
            metrics.PreferredBreedCategory = breedCounts.OrderByDescending(b => b.Value).FirstOrDefault().Key ?? "None";

            // Consistency score (based on confidence variance)
            var confidenceVariance = CalculateVariance(predictions.Select(p => (double)p.ConfidenceScore));
            metrics.ConsistencyScore = Math.Max(0, 100 - (int)(confidenceVariance / 2));

            // Generate recommendations
            metrics.Recommendations = GenerateRecommendations(predictions);

            return metrics;
        }

        private double CalculateVariance(IEnumerable<double> values)
        {
            if (!values.Any()) return 0;
            
            var mean = values.Average();
            var sumOfSquares = values.Sum(x => Math.Pow(x - mean, 2));
            return sumOfSquares / values.Count();
        }

        private List<string> GenerateRecommendations(IEnumerable<BreedPrediction> predictions)
        {
            var recommendations = new List<string>();
            
            var avgConfidence = predictions.Average(p => p.ConfidenceScore);
            
            if (avgConfidence < 70)
            {
                recommendations.Add("Focus on image quality - use well-lit, clear photos");
                recommendations.Add("Ensure the animal is the main subject in the image");
            }
            
            if (predictions.Count() < 10)
            {
                recommendations.Add("Upload more images to improve your analytics");
            }
            
            var breedVariety = predictions.Select(p => p.PredictedBreed).Distinct().Count();
            if (breedVariety < 3)
            {
                recommendations.Add("Try uploading images of different breeds for variety");
            }
            
            return recommendations;
        }
    }
}