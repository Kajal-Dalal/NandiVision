namespace NandiVision.Services
{
    public interface IApiHealthService
    {
        Task<bool> IsApiHealthyAsync();
        Task<ApiHealthStatus> GetApiStatusAsync();
        Task<string> GetApiVersionAsync();
    }

    public class ApiHealthStatus
    {
        public bool IsHealthy { get; set; }
        public string Status { get; set; } = string.Empty;
        public string Message { get; set; } = string.Empty;
        public bool ModelLoaded { get; set; }
        public DateTime LastChecked { get; set; }
        public TimeSpan ResponseTime { get; set; }
    }
}