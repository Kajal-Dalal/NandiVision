using NandiVision.Models.DTOs;

namespace NandiVision.Services
{
    public class HybridPredictionService : IPredictionService
    {
        private readonly PredictionService _realService;
        private readonly MockPredictionService _mockService;
        private readonly IApiHealthService _healthService;
        private readonly ILogger<HybridPredictionService> _logger;
        private readonly IConfiguration _configuration;

        public HybridPredictionService(
            HttpClient httpClient,
            IApiHealthService healthService,
            ILogger<HybridPredictionService> logger,
            ILoggerFactory loggerFactory,
            IConfiguration configuration)
        {
            _realService = new PredictionService(httpClient, configuration, 
                loggerFactory.CreateLogger<PredictionService>());
            _mockService = new MockPredictionService(loggerFactory.CreateLogger<MockPredictionService>());
            _healthService = healthService;
            _logger = logger;
            _configuration = configuration;
        }

        public async Task<PredictionApiResponse> PredictBreedAsync(IFormFile imageFile)
        {
            // Check if we should use mock service (for development/testing)
            var useMockService = _configuration.GetValue<bool>("AIApiSettings:UseMockService", false);
            
            if (useMockService)
            {
                _logger.LogInformation("Using mock service as configured");
                return await _mockService.PredictBreedAsync(imageFile);
            }

            // Check if real API is available
            var isApiHealthy = await _healthService.IsApiHealthyAsync();
            
            if (isApiHealthy)
            {
                _logger.LogInformation("Using real AI API service");
                var result = await _realService.PredictBreedAsync(imageFile);
                
                // If real service fails, fall back to mock
                if (!result.Success)
                {
                    _logger.LogWarning("Real AI service failed, falling back to mock service");
                    var mockResult = await _mockService.PredictBreedAsync(imageFile);
                    
                    // Add note that this is a fallback prediction
                    if (mockResult.Success)
                    {
                        mockResult.Error = "Note: AI service unavailable, showing demo prediction";
                    }
                    
                    return mockResult;
                }
                
                return result;
            }
            else
            {
                _logger.LogWarning("AI API is not healthy, using mock service");
                var mockResult = await _mockService.PredictBreedAsync(imageFile);
                
                // Add note that this is a fallback prediction
                if (mockResult.Success)
                {
                    mockResult.Error = "Note: AI service unavailable, showing demo prediction";
                }
                
                return mockResult;
            }
        }

        public async Task<PredictionApiResponse> PredictBreedAsync(string imagePath)
        {
            // Check if we should use mock service (for development/testing)
            var useMockService = _configuration.GetValue<bool>("AIApiSettings:UseMockService", false);
            
            if (useMockService)
            {
                _logger.LogInformation("Using mock service as configured");
                return await _mockService.PredictBreedAsync(imagePath);
            }

            // Check if real API is available
            var isApiHealthy = await _healthService.IsApiHealthyAsync();
            
            if (isApiHealthy)
            {
                _logger.LogInformation("Using real AI API service");
                var result = await _realService.PredictBreedAsync(imagePath);
                
                // If real service fails, fall back to mock
                if (!result.Success)
                {
                    _logger.LogWarning("Real AI service failed, falling back to mock service");
                    var mockResult = await _mockService.PredictBreedAsync(imagePath);
                    
                    // Add note that this is a fallback prediction
                    if (mockResult.Success)
                    {
                        mockResult.Error = "Note: AI service unavailable, showing demo prediction";
                    }
                    
                    return mockResult;
                }
                
                return result;
            }
            else
            {
                _logger.LogWarning("AI API is not healthy, using mock service");
                var mockResult = await _mockService.PredictBreedAsync(imagePath);
                
                // Add note that this is a fallback prediction
                if (mockResult.Success)
                {
                    mockResult.Error = "Note: AI service unavailable, showing demo prediction";
                }
                
                return mockResult;
            }
        }
    }
}