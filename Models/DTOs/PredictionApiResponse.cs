namespace NandiVision.Models.DTOs
{
    public class PredictionApiResponse
    {
        public string Breed { get; set; } = string.Empty;
        public decimal Confidence { get; set; }
        public bool Success { get; set; } = true;
        public string? Error { get; set; }
    }
}