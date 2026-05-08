using NandiVision.Models;

namespace NandiVision.Repositories
{
    public interface IBreedInfoRepository
    {
        Task<IEnumerable<BreedInfo>> GetAllAsync();
        Task<BreedInfo?> GetByIdAsync(int id);
        Task<BreedInfo?> GetByBreedNameAsync(string breedName);
        Task<BreedInfo> AddAsync(BreedInfo breedInfo);
        Task<BreedInfo> UpdateAsync(BreedInfo breedInfo);
        Task<bool> DeleteAsync(int id);
    }
}