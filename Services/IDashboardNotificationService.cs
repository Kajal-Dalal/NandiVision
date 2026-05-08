namespace NandiVision.Services
{
    public interface IDashboardNotificationService
    {
        Task NotifyNewPredictionAsync(string userId, object predictionData);
        Task NotifySystemStatsUpdateAsync(object statsData);
        Task NotifyApiStatusChangeAsync(bool isHealthy, string message);
        Task NotifyUserActivityAsync(string userId, string activity);
    }
}