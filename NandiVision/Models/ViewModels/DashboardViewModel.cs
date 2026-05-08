namespace NandiVision.Models.ViewModels
{
    public class DashboardViewModel
    {
        public int TotalPredictions { get; set; }
        public int UserPredictions { get; set; }
        public int TotalUsers { get; set; }
        public decimal AverageConfidence { get; set; }
        public IEnumerable<BreedPrediction> RecentPredictions { get; set; } = new List<BreedPrediction>();
        public Dictionary<string, int> BreedStatistics { get; set; } = new Dictionary<string, int>();
        public string MostPredictedBreed { get; set; } = string.Empty;
        public bool IsAdmin { get; set; }
    }
}