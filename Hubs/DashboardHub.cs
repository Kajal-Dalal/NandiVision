using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.SignalR;

namespace NandiVision.Hubs
{
    [Authorize]
    public class DashboardHub : Hub
    {
        private readonly ILogger<DashboardHub> _logger;

        public DashboardHub(ILogger<DashboardHub> logger)
        {
            _logger = logger;
        }

        public async Task JoinDashboardGroup()
        {
            var userId = Context.UserIdentifier;
            var isAdmin = Context.User?.IsInRole("Admin") ?? false;
            
            if (isAdmin)
            {
                await Groups.AddToGroupAsync(Context.ConnectionId, "AdminDashboard");
                _logger.LogInformation($"Admin user {userId} joined dashboard group");
            }
            else
            {
                await Groups.AddToGroupAsync(Context.ConnectionId, $"UserDashboard_{userId}");
                _logger.LogInformation($"User {userId} joined personal dashboard group");
            }
        }

        public async Task LeaveDashboardGroup()
        {
            var userId = Context.UserIdentifier;
            var isAdmin = Context.User?.IsInRole("Admin") ?? false;
            
            if (isAdmin)
            {
                await Groups.RemoveFromGroupAsync(Context.ConnectionId, "AdminDashboard");
            }
            else
            {
                await Groups.RemoveFromGroupAsync(Context.ConnectionId, $"UserDashboard_{userId}");
            }
        }

        public override async Task OnConnectedAsync()
        {
            await JoinDashboardGroup();
            await base.OnConnectedAsync();
        }

        public override async Task OnDisconnectedAsync(Exception? exception)
        {
            await LeaveDashboardGroup();
            await base.OnDisconnectedAsync(exception);
        }
    }
}