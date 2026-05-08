using System.Diagnostics;
using Newtonsoft.Json;

namespace NandiVision.Services
{
    public class ApiHealthService : IApiHealthService
    {
        private readonly HttpClient _httpClient;
        private readonly IConfiguration _configuration;
        private readonly ILogger<ApiHealthService> _logger;
        private ApiHealthStatus? _cachedStatus;
        private DateTime _lastCacheUpdate = DateTime.MinValue;
        private readonly TimeSpan _cacheTimeout = TimeSpan.FromMinutes(1);

        public ApiHealthService(HttpClient httpClient, IConfiguration configuration, ILogger<ApiHealthService> logger)
        {
            _httpClient = httpClient;
            _configuration = configuration;
            _logger = logger;

            var baseUrl = _configuration["AIApiSettings:BaseUrl"];
            _httpClient.BaseAddress = new Uri(baseUrl ?? "http://localhost:8000");
            _httpClient.Timeout = TimeSpan.FromSeconds(10); // Shorter timeout for health checks
        }

        public async Task<bool> IsApiHealthyAsync()
        {
            var status = await GetApiStatusAsync();
            return status.IsHealthy && status.ModelLoaded;
        }

        public async Task<ApiHealthStatus> GetApiStatusAsync()
        {
            // Return cached status if still valid
            if (_cachedStatus != null && DateTime.UtcNow - _lastCacheUpdate < _cacheTimeout)
            {
                return _cachedStatus;
            }

            var stopwatch = Stopwatch.StartNew();
            var status = new ApiHealthStatus
            {
                LastChecked = DateTime.UtcNow
            };

            try
            {
                var response = await _httpClient.GetAsync("/health");
                stopwatch.Stop();
                status.ResponseTime = stopwatch.Elapsed;

                if (response.IsSuccessStatusCode)
                {
                    var content = await response.Content.ReadAsStringAsync();
                    var healthResponse = JsonConvert.DeserializeObject<dynamic>(content);

                    status.IsHealthy = true;
                    status.Status = healthResponse?.status?.ToString() ?? "unknown";
                    status.Message = healthResponse?.message?.ToString() ?? "API is responding";
                    status.ModelLoaded = healthResponse?.model_loaded ?? false;
                }
                else
                {
                    status.IsHealthy = false;
                    status.Status = "unhealthy";
                    status.Message = $"API returned {response.StatusCode}";
                    status.ModelLoaded = false;
                }
            }
            catch (TaskCanceledException)
            {
                stopwatch.Stop();
                status.ResponseTime = stopwatch.Elapsed;
                status.IsHealthy = false;
                status.Status = "timeout";
                status.Message = "API health check timed out";
                status.ModelLoaded = false;
                _logger.LogWarning("AI API health check timed out");
            }
            catch (HttpRequestException ex)
            {
                stopwatch.Stop();
                status.ResponseTime = stopwatch.Elapsed;
                status.IsHealthy = false;
                status.Status = "connection_error";
                status.Message = "Unable to connect to AI API";
                status.ModelLoaded = false;
                _logger.LogWarning(ex, "Unable to connect to AI API for health check");
            }
            catch (Exception ex)
            {
                stopwatch.Stop();
                status.ResponseTime = stopwatch.Elapsed;
                status.IsHealthy = false;
                status.Status = "error";
                status.Message = "Health check failed";
                status.ModelLoaded = false;
                _logger.LogError(ex, "Error during AI API health check");
            }

            // Cache the result
            _cachedStatus = status;
            _lastCacheUpdate = DateTime.UtcNow;

            return status;
        }

        public async Task<string> GetApiVersionAsync()
        {
            try
            {
                var response = await _httpClient.GetAsync("/");
                if (response.IsSuccessStatusCode)
                {
                    var content = await response.Content.ReadAsStringAsync();
                    var rootResponse = JsonConvert.DeserializeObject<dynamic>(content);
                    return rootResponse?.version?.ToString() ?? "unknown";
                }
            }
            catch (Exception ex)
            {
                _logger.LogWarning(ex, "Unable to get AI API version");
            }

            return "unknown";
        }
    }
}