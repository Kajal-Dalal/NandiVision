namespace NandiVision.Models.ViewModels
{
    public class AnalyticsViewModel
    {
        public bool IsAdmin { get; set; }
        public int TotalPredictions { get; set; }
        public List<BreedPrediction> Predictions { get; set; } = new();
        
        // Calculated Analytics
        public decimal AverageConfidence { get; set; }
        public string MostPredictedBreed { get; set; } = string.Empty;
        public int HighConfidencePredictions { get; set; }
        public int MediumConfidencePredictions { get; set; }
        public int LowConfidencePredictions { get; set; }
        public Dictionary<string, int> BreedCounts { get; set; } = new();
        public Dictionary<string, decimal> BreedAverageConfidence { get; set; } = new();
        public Dictionary<int, int> PredictionsByHour { get; set; } = new();
        public Dictionary<string, int> PredictionsByDay { get; set; } = new();
        public List<TrendData> WeeklyTrends { get; set; } = new();
        public List<AccuracyMetric> AccuracyMetrics { get; set; } = new();

        public void CalculateAnalytics()
        {
            if (!Predictions.Any()) return;

            // Basic statistics
            AverageConfidence = Predictions.Average(p => p.ConfidenceScore);
            
            // Confidence distribution
            HighConfidencePredictions = Predictions.Count(p => p.ConfidenceScore >= 80);
            MediumConfidencePredictions = Predictions.Count(p => p.ConfidenceScore >= 60 && p.ConfidenceScore < 80);
            LowConfidencePredictions = Predictions.Count(p => p.ConfidenceScore < 60);

            // Breed statistics
            BreedCounts = Predictions
                .GroupBy(p => p.PredictedBreed)
                .ToDictionary(g => g.Key, g => g.Count());

            BreedAverageConfidence = Predictions
                .GroupBy(p => p.PredictedBreed)
                .ToDictionary(g => g.Key, g => g.Average(p => p.ConfidenceScore));

            MostPredictedBreed = BreedCounts.OrderByDescending(b => b.Value).FirstOrDefault().Key ?? "None";

            // Time-based analytics
            PredictionsByHour = Predictions
                .GroupBy(p => p.CreatedAt.Hour)
                .ToDictionary(g => g.Key, g => g.Count());

            PredictionsByDay = Predictions
                .GroupBy(p => p.CreatedAt.DayOfWeek.ToString())
                .ToDictionary(g => g.Key, g => g.Count());

            // Weekly trends (last 4 weeks)
            CalculateWeeklyTrends();

            // Accuracy metrics
            CalculateAccuracyMetrics();
        }

        private void CalculateWeeklyTrends()
        {
            var fourWeeksAgo = DateTime.UtcNow.AddDays(-28);
            var weeklyPredictions = Predictions
                .Where(p => p.CreatedAt >= fourWeeksAgo)
                .GroupBy(p => GetWeekNumber(p.CreatedAt))
                .OrderBy(g => g.Key);

            foreach (var week in weeklyPredictions)
            {
                WeeklyTrends.Add(new TrendData
                {
                    Period = $"Week {week.Key}",
                    Count = week.Count(),
                    AverageConfidence = week.Average(p => p.ConfidenceScore)
                });
            }
        }

        private void CalculateAccuracyMetrics()
        {
            foreach (var breedGroup in BreedCounts.Where(b => b.Value >= 5)) // Only breeds with 5+ predictions
            {
                var breedPredictions = Predictions.Where(p => p.PredictedBreed == breedGroup.Key);
                
                AccuracyMetrics.Add(new AccuracyMetric
                {
                    BreedName = breedGroup.Key,
                    TotalPredictions = breedGroup.Value,
                    AverageConfidence = breedPredictions.Average(p => p.ConfidenceScore),
                    HighConfidenceCount = breedPredictions.Count(p => p.ConfidenceScore >= 80),
                    AccuracyScore = CalculateAccuracyScore(breedPredictions)
                });
            }

            AccuracyMetrics = AccuracyMetrics.OrderByDescending(a => a.AccuracyScore).ToList();
        }

        private decimal CalculateAccuracyScore(IEnumerable<BreedPrediction> predictions)
        {
            // Simple accuracy score based on confidence distribution
            var total = predictions.Count();
            var highConfidence = predictions.Count(p => p.ConfidenceScore >= 80);
            var mediumConfidence = predictions.Count(p => p.ConfidenceScore >= 60 && p.ConfidenceScore < 80);
            
            return ((highConfidence * 1.0m) + (mediumConfidence * 0.7m)) / total * 100;
        }

        private int GetWeekNumber(DateTime date)
        {
            var jan1 = new DateTime(date.Year, 1, 1);
            var daysOffset = DayOfWeek.Thursday - jan1.DayOfWeek;
            var firstThursday = jan1.AddDays(daysOffset);
            var cal = System.Globalization.CultureInfo.CurrentCulture.Calendar;
            var firstWeek = cal.GetWeekOfYear(firstThursday, System.Globalization.CalendarWeekRule.FirstFourDayWeek, DayOfWeek.Monday);
            var weekNum = cal.GetWeekOfYear(date, System.Globalization.CalendarWeekRule.FirstFourDayWeek, DayOfWeek.Monday);
            return weekNum;
        }
    }

    public class TrendData
    {
        public string Period { get; set; } = string.Empty;
        public int Count { get; set; }
        public decimal AverageConfidence { get; set; }
    }

    public class AccuracyMetric
    {
        public string BreedName { get; set; } = string.Empty;
        public int TotalPredictions { get; set; }
        public decimal AverageConfidence { get; set; }
        public int HighConfidenceCount { get; set; }
        public decimal AccuracyScore { get; set; }
    }
}