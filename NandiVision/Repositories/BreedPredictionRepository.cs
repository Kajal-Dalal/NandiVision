using Microsoft.EntityFrameworkCore;
using NandiVision.Data;
using NandiVision.Models;

namespace NandiVision.Repositories
{
    public class BreedPredictionRepository : IBreedPredictionRepository
    {
        private readonly ApplicationDbContext _context;

        public BreedPredictionRepository(ApplicationDbContext context)
        {
            _context = context;
        }

        public async Task<BreedPrediction> AddAsync(BreedPrediction prediction)
        {
            _context.BreedPredictions.Add(prediction);
            await _context.SaveChangesAsync();
            return prediction;
        }

        public async Task<IEnumerable<BreedPrediction>> GetByUserIdAsync(string userId)
        {
            return await _context.BreedPredictions
                .Where(p => p.UserId == userId)
                .Include(p => p.User)
                .OrderByDescending(p => p.CreatedAt)
                .ToListAsync();
        }

        public async Task<IEnumerable<BreedPrediction>> GetAllAsync()
        {
            return await _context.BreedPredictions
                .Include(p => p.User)
                .OrderByDescending(p => p.CreatedAt)
                .ToListAsync();
        }

        public async Task<BreedPrediction?> GetByIdAsync(int id)
        {
            return await _context.BreedPredictions
                .Include(p => p.User)
                .FirstOrDefaultAsync(p => p.Id == id);
        }

        public async Task<int> GetTotalCountAsync()
        {
            return await _context.BreedPredictions.CountAsync();
        }

        public async Task<int> GetCountByUserIdAsync(string userId)
        {
            return await _context.BreedPredictions
                .CountAsync(p => p.UserId == userId);
        }

        public async Task<IEnumerable<BreedPrediction>> GetRecentPredictionsAsync(int count = 10)
        {
            return await _context.BreedPredictions
                .Include(p => p.User)
                .OrderByDescending(p => p.CreatedAt)
                .Take(count)
                .ToListAsync();
        }

        public async Task<Dictionary<string, int>> GetBreedStatisticsAsync()
        {
            return await _context.BreedPredictions
                .GroupBy(p => p.PredictedBreed)
                .Select(g => new { Breed = g.Key, Count = g.Count() })
                .ToDictionaryAsync(x => x.Breed, x => x.Count);
        }

        public async Task<bool> DeleteAsync(int id)
        {
            var prediction = await _context.BreedPredictions.FindAsync(id);
            if (prediction == null)
                return false;

            _context.BreedPredictions.Remove(prediction);
            await _context.SaveChangesAsync();
            return true;
        }

        public async Task<BreedPrediction> UpdateAsync(BreedPrediction prediction)
        {
            _context.BreedPredictions.Update(prediction);
            await _context.SaveChangesAsync();
            return prediction;
        }
    }
}