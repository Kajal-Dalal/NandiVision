namespace NandiVision.Models.ViewModels
{
    public class PredictionResultViewModel
    {
        public string PredictedBreed { get; set; } = string.Empty;
        public decimal ConfidenceScore { get; set; }
        public string ImagePath { get; set; } = string.Empty;
        public DateTime PredictionTime { get; set; }
        public BreedInfo? BreedDetails { get; set; }
    }
}