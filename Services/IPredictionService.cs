using NandiVision.Models.DTOs;

namespace NandiVision.Services
{
    public interface IPredictionService
    {
        Task<PredictionApiResponse> PredictBreedAsync(IFormFile imageFile);
        Task<PredictionApiResponse> PredictBreedAsync(string imagePath);
    }
}