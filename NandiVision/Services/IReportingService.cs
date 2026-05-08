using NandiVision.Models.ViewModels;

namespace NandiVision.Services
{
    public interface IReportingService
    {
        Task<SystemReportViewModel> GenerateSystemReportAsync();
        Task<UserReportViewModel> GenerateUserReportAsync(string userId);
        Task<byte[]> ExportToPdfAsync(object reportData, string reportType);
        Task<byte[]> ExportToCsvAsync(IEnumerable<object> data, string[] headers);
        Task<PerformanceMetrics> GetPerformanceMetricsAsync(DateTime startDate, DateTime endDate);
        Task<List<TrendAnalysis>> GetTrendAnalysisAsync(int days = 30);
    }

    public class SystemReportViewModel
    {
        public DateTime GeneratedAt { get; set; }
        public int TotalUsers { get; set; }
        public int TotalPredictions { get; set; }
        public decimal SystemAverageConfidence { get; set; }
        public Dictionary<string, int> BreedDistribution { get; set; } = new();
        public Dictionary<string, decimal> BreedAccuracy { get; set; } = new();
        public List<DailyUsageStats> DailyUsage { get; set; } = new();
        public List<UserActivitySummary> TopUsers { get; set; } = new();
        public ApiHealthMetrics ApiHealth { get; set; } = new();
    }

    public class UserReportViewModel
    {
        public string UserId { get; set; } = string.Empty;
        public string UserName { get; set; } = string.Empty;
        public DateTime GeneratedAt { get; set; }
        public int TotalPredictions { get; set; }
        public decimal AverageConfidence { get; set; }
        public Dictionary<string, int> UserBreedDistribution { get; set; } = new();
        public List<PredictionSummary> RecentPredictions { get; set; } = new();
        public UserPerformanceMetrics Performance { get; set; } = new();
    }

    public class PerformanceMetrics
    {
        public decimal AverageResponseTime { get; set; }
        public decimal SuccessRate { get; set; }
        public int TotalRequests { get; set; }
        public int FailedRequests { get; set; }
        public Dictionary<string, int> ErrorTypes { get; set; } = new();
    }

    public class TrendAnalysis
    {
        public DateTime Date { get; set; }
        public int PredictionCount { get; set; }
        public decimal AverageConfidence { get; set; }
        public int UniqueUsers { get; set; }
        public string TrendDirection { get; set; } = string.Empty; // "up", "down", "stable"
    }

    public class DailyUsageStats
    {
        public DateTime Date { get; set; }
        public int PredictionCount { get; set; }
        public int ActiveUsers { get; set; }
        public decimal AverageConfidence { get; set; }
    }

    public class UserActivitySummary
    {
        public string UserId { get; set; } = string.Empty;
        public string UserName { get; set; } = string.Empty;
        public int PredictionCount { get; set; }
        public decimal AverageConfidence { get; set; }
        public DateTime LastActivity { get; set; }
    }

    public class ApiHealthMetrics
    {
        public bool IsHealthy { get; set; }
        public decimal UptimePercentage { get; set; }
        public decimal AverageResponseTime { get; set; }
        public int TotalHealthChecks { get; set; }
        public int FailedHealthChecks { get; set; }
    }

    public class PredictionSummary
    {
        public int Id { get; set; }
        public string Breed { get; set; } = string.Empty;
        public decimal Confidence { get; set; }
        public DateTime CreatedAt { get; set; }
        public string ImagePath { get; set; } = string.Empty;
    }

    public class UserPerformanceMetrics
    {
        public decimal ImprovementTrend { get; set; }
        public string PreferredBreedCategory { get; set; } = string.Empty;
        public int ConsistencyScore { get; set; }
        public List<string> Recommendations { get; set; } = new();
    }
}