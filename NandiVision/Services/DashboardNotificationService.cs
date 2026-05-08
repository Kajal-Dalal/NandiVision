using Microsoft.AspNetCore.SignalR;
using NandiVision.Hubs;

namespace NandiVision.Services
{
    public class DashboardNotificationService : IDashboardNotificationService
    {
        private readonly IHubContext<DashboardHub> _hubContext;
        private readonly ILogger<DashboardNotificationService> _logger;

        public DashboardNotificationService(
            IHubContext<DashboardHub> hubContext,
            ILogger<DashboardNotificationService> logger)
        {
            _hubContext = hubContext;
            _logger = logger;
        }

        public async Task NotifyNewPredictionAsync(string userId, object predictionData)
        {
            try
            {
                // Notify the specific user
                await _hubContext.Clients.Group($"UserDashboard_{userId}")
                    .SendAsync("NewPrediction", predictionData);

                // Notify all admins
                await _hubContext.Clients.Group("AdminDashboard")
                    .SendAsync("NewPrediction", predictionData);

                _logger.LogInformation($"Notified new prediction for user {userId}");
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, $"Error notifying new prediction for user {userId}");
            }
        }

        public async Task NotifySystemStatsUpdateAsync(object statsData)
        {
            try
            {
                // Notify all connected clients
                await _hubContext.Clients.All.SendAsync("SystemStatsUpdate", statsData);
                
                _logger.LogDebug("Notified system stats update to all clients");
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error notifying system stats update");
            }
        }

        public async Task NotifyApiStatusChangeAsync(bool isHealthy, string message)
        {
            try
            {
                var statusData = new
                {
                    isHealthy = isHealthy,
                    message = message,
                    timestamp = DateTime.UtcNow
                };

                // Notify all admins about API status changes
                await _hubContext.Clients.Group("AdminDashboard")
                    .SendAsync("ApiStatusChange", statusData);

                _logger.LogInformation($"Notified API status change: {(isHealthy ? "Healthy" : "Unhealthy")} - {message}");
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error notifying API status change");
            }
        }

        public async Task NotifyUserActivityAsync(string userId, string activity)
        {
            try
            {
                var activityData = new
                {
                    userId = userId,
                    activity = activity,
                    timestamp = DateTime.UtcNow
                };

                // Notify admins about user activity
                await _hubContext.Clients.Group("AdminDashboard")
                    .SendAsync("UserActivity", activityData);

                _logger.LogDebug($"Notified user activity: {userId} - {activity}");
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, $"Error notifying user activity for {userId}");
            }
        }
    }
}