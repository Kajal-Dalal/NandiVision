using Microsoft.EntityFrameworkCore;
using NandiVision.Data;
using NandiVision.Models;

namespace NandiVision.Repositories
{
    public class BreedInfoRepository : IBreedInfoRepository
    {
        private readonly ApplicationDbContext _context;

        public BreedInfoRepository(ApplicationDbContext context)
        {
            _context = context;
        }

        public async Task<IEnumerable<BreedInfo>> GetAllAsync()
        {
            return await _context.BreedInfos
                .OrderBy(b => b.BreedName)
                .ToListAsync();
        }

        public async Task<BreedInfo?> GetByIdAsync(int id)
        {
            return await _context.BreedInfos.FindAsync(id);
        }

        public async Task<BreedInfo?> GetByBreedNameAsync(string breedName)
        {
            return await _context.BreedInfos
                .FirstOrDefaultAsync(b => b.BreedName.ToLower() == breedName.ToLower());
        }

        public async Task<BreedInfo> AddAsync(BreedInfo breedInfo)
        {
            _context.BreedInfos.Add(breedInfo);
            await _context.SaveChangesAsync();
            return breedInfo;
        }

        public async Task<BreedInfo> UpdateAsync(BreedInfo breedInfo)
        {
            _context.BreedInfos.Update(breedInfo);
            await _context.SaveChangesAsync();
            return breedInfo;
        }

        public async Task<bool> DeleteAsync(int id)
        {
            var breedInfo = await _context.BreedInfos.FindAsync(id);
            if (breedInfo == null)
                return false;

            _context.BreedInfos.Remove(breedInfo);
            await _context.SaveChangesAsync();
            return true;
        }
    }
}