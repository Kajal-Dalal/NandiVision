using NandiVision.Models;

namespace NandiVision.Repositories
{
    public interface IBreedPredictionRepository
    {
        Task<BreedPrediction> AddAsync(BreedPrediction prediction);
        Task<IEnumerable<BreedPrediction>> GetByUserIdAsync(string userId);
        Task<IEnumerable<BreedPrediction>> GetAllAsync();
        Task<BreedPrediction?> GetByIdAsync(int id);
        Task<int> GetTotalCountAsync();
        Task<int> GetCountByUserIdAsync(string userId);
        Task<IEnumerable<BreedPrediction>> GetRecentPredictionsAsync(int count = 10);
        Task<Dictionary<string, int>> GetBreedStatisticsAsync();
        Task<bool> DeleteAsync(int id);
        Task<BreedPrediction> UpdateAsync(BreedPrediction prediction);
    }
}