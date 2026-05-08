using NandiVision.Models.DTOs;
using Newtonsoft.Json;
using System.Text;

namespace NandiVision.Services
{
    public class PredictionService : IPredictionService
    {
        private readonly HttpClient _httpClient;
        private readonly IConfiguration _configuration;
        private readonly ILogger<PredictionService> _logger;

        public PredictionService(HttpClient httpClient, IConfiguration configuration, ILogger<PredictionService> logger)
        {
            _httpClient = httpClient;
            _configuration = configuration;
            _logger = logger;

            var baseUrl = _configuration["AIApiSettings:BaseUrl"];
            var timeoutSeconds = _configuration.GetValue<int>("AIApiSettings:TimeoutSeconds");
            
            _httpClient.BaseAddress = new Uri(baseUrl ?? "http://localhost:8000");
            _httpClient.Timeout = TimeSpan.FromSeconds(timeoutSeconds);
            
            // Add headers
            _httpClient.DefaultRequestHeaders.Add("User-Agent", "NandiVision-WebApp/1.0");
        }

        public async Task<PredictionApiResponse> PredictBreedAsync(IFormFile imageFile)
        {
            try
            {
                // First check if API is healthy
                var healthCheck = await CheckApiHealthAsync();
                if (!healthCheck)
                {
                    return new PredictionApiResponse 
                    { 
                        Success = false, 
                        Error = "AI service is currently unavailable. Please try again later." 
                    };
                }

                using var content = new MultipartFormDataContent();
                using var fileContent = new StreamContent(imageFile.OpenReadStream());
                
                // Set proper content type
                var contentType = imageFile.ContentType;
                if (string.IsNullOrEmpty(contentType))
                {
                    contentType = GetContentTypeFromExtension(imageFile.FileName);
                }
                
                fileContent.Headers.ContentType = new System.Net.Http.Headers.MediaTypeHeaderValue(contentType);
                content.Add(fileContent, "file", imageFile.FileName);

                var endpoint = _configuration["AIApiSettings:PredictEndpoint"] ?? "/predict";
                
                _logger.LogInformation($"Sending prediction request to AI API: {_httpClient.BaseAddress}{endpoint}");
                
                var response = await _httpClient.PostAsync(endpoint, content);

                if (response.IsSuccessStatusCode)
                {
                    var jsonResponse = await response.Content.ReadAsStringAsync();
                    _logger.LogInformation($"AI API response: {jsonResponse}");
                    
                    var result = JsonConvert.DeserializeObject<PredictionApiResponse>(jsonResponse);
                    
                    if (result != null && result.Success)
                    {
                        _logger.LogInformation($"Successful prediction: {result.Breed} with {result.Confidence}% confidence");
                        return result;
                    }
                    else
                    {
                        _logger.LogWarning($"AI API returned unsuccessful result: {jsonResponse}");
                        return new PredictionApiResponse 
                        { 
                            Success = false, 
                            Error = result?.Error ?? "Invalid response from AI service" 
                        };
                    }
                }
                else
                {
                    var errorContent = await response.Content.ReadAsStringAsync();
                    _logger.LogError($"AI API returned error {response.StatusCode}: {errorContent}");
                    
                    return new PredictionApiResponse 
                    { 
                        Success = false, 
                        Error = $"AI service error ({response.StatusCode}): {GetUserFriendlyError(errorContent)}" 
                    };
                }
            }
            catch (TaskCanceledException ex) when (ex.InnerException is TimeoutException)
            {
                _logger.LogError("AI API request timed out");
                return new PredictionApiResponse 
                { 
                    Success = false, 
                    Error = "Request timed out. The AI service is taking too long to respond. Please try again." 
                };
            }
            catch (HttpRequestException ex)
            {
                _logger.LogError(ex, "Network error calling AI API");
                return new PredictionApiResponse 
                { 
                    Success = false, 
                    Error = "Unable to connect to AI service. Please check your internet connection and try again." 
                };
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Unexpected error calling AI API");
                return new PredictionApiResponse 
                { 
                    Success = false, 
                    Error = "An unexpected error occurred while processing your image. Please try again later." 
                };
            }
        }

        public async Task<PredictionApiResponse> PredictBreedAsync(string imagePath)
        {
            try
            {
                if (!File.Exists(imagePath))
                {
                    return new PredictionApiResponse 
                    { 
                        Success = false, 
                        Error = "Image file not found" 
                    };
                }

                // First check if API is healthy
                var healthCheck = await CheckApiHealthAsync();
                if (!healthCheck)
                {
                    return new PredictionApiResponse 
                    { 
                        Success = false, 
                        Error = "AI service is currently unavailable. Please try again later." 
                    };
                }

                using var content = new MultipartFormDataContent();
                var fileBytes = await File.ReadAllBytesAsync(imagePath);
                var fileContent = new ByteArrayContent(fileBytes);
                
                var contentType = GetContentTypeFromExtension(imagePath);
                fileContent.Headers.ContentType = new System.Net.Http.Headers.MediaTypeHeaderValue(contentType);
                content.Add(fileContent, "file", Path.GetFileName(imagePath));

                var endpoint = _configuration["AIApiSettings:PredictEndpoint"] ?? "/predict";
                var response = await _httpClient.PostAsync(endpoint, content);

                if (response.IsSuccessStatusCode)
                {
                    var jsonResponse = await response.Content.ReadAsStringAsync();
                    var result = JsonConvert.DeserializeObject<PredictionApiResponse>(jsonResponse);
                    
                    if (result != null && result.Success)
                    {
                        return result;
                    }
                    else
                    {
                        return new PredictionApiResponse 
                        { 
                            Success = false, 
                            Error = result?.Error ?? "Invalid response from AI service" 
                        };
                    }
                }
                else
                {
                    var errorContent = await response.Content.ReadAsStringAsync();
                    _logger.LogError($"AI API returned error {response.StatusCode}: {errorContent}");
                    
                    return new PredictionApiResponse 
                    { 
                        Success = false, 
                        Error = $"AI service error: {GetUserFriendlyError(errorContent)}" 
                    };
                }
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error calling AI API with file path");
                return new PredictionApiResponse 
                { 
                    Success = false, 
                    Error = "Unable to process image. Please try again later." 
                };
            }
        }

        private async Task<bool> CheckApiHealthAsync()
        {
            try
            {
                var response = await _httpClient.GetAsync("/health");
                return response.IsSuccessStatusCode;
            }
            catch (Exception ex)
            {
                _logger.LogWarning(ex, "Health check failed for AI API");
                return false;
            }
        }

        private string GetContentTypeFromExtension(string fileName)
        {
            var extension = Path.GetExtension(fileName).ToLowerInvariant();
            return extension switch
            {
                ".jpg" or ".jpeg" => "image/jpeg",
                ".png" => "image/png",
                ".gif" => "image/gif",
                ".bmp" => "image/bmp",
                _ => "image/jpeg"
            };
        }

        private string GetUserFriendlyError(string errorContent)
        {
            try
            {
                // Try to parse error response
                var errorObj = JsonConvert.DeserializeObject<dynamic>(errorContent);
                if (errorObj?.detail != null)
                {
                    return errorObj.detail.ToString();
                }
            }
            catch
            {
                // If parsing fails, return generic message
            }
            
            return "Unable to process the image. Please ensure it's a clear photo of cattle or buffalo.";
        }
    }
}