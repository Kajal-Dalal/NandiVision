using Microsoft.AspNetCore.Identity;

namespace NandiVision.Models.ViewModels
{
    public class AdminDashboardViewModel
    {
        public int TotalUsers { get; set; }
        public int TotalPredictions { get; set; }
        public int TotalBreeds { get; set; }
        public decimal AverageConfidence { get; set; }
        public IEnumerable<BreedPrediction> RecentPredictions { get; set; } = new List<BreedPrediction>();
        public Dictionary<string, int> BreedStatistics { get; set; } = new Dictionary<string, int>();
        public IEnumerable<ApplicationUser> RecentUsers { get; set; } = new List<ApplicationUser>();
        public Dictionary<string, int> MonthlyPredictions { get; set; } = new Dictionary<string, int>();
    }
}