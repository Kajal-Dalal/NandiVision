using NandiVision.Models.DTOs;

namespace NandiVision.Services
{
    public class MockPredictionService : IPredictionService
    {
        private readonly ILogger<MockPredictionService> _logger;
        private readonly Random _random;

        // Realistic breed data with typical confidence ranges
        private readonly (string Breed, string Type, double MinConf, double MaxConf)[] _breedData =
        {
            ("Murrah",        "Buffalo", 82, 97),
            ("Nili-Ravi",     "Buffalo", 78, 95),
            ("Surti",         "Buffalo", 74, 92),
            ("Jaffarabadi",   "Buffalo", 70, 90),
            ("Gir",           "Cattle",  80, 96),
            ("Sahiwal",       "Cattle",  78, 95),
            ("Red Sindhi",    "Cattle",  75, 93),
            ("Tharparkar",    "Cattle",  72, 91),
            ("Kankrej",       "Cattle",  73, 92),
            ("Ongole",        "Cattle",  76, 94),
            ("Hariana",       "Cattle",  71, 90),
            ("Rathi",         "Cattle",  69, 88),
        };

        public MockPredictionService(ILogger<MockPredictionService> logger)
        {
            _logger = logger;
            _random = new Random();
        }

        public async Task<PredictionApiResponse> PredictBreedAsync(IFormFile imageFile)
        {
            // Simulate realistic AI processing time (1.5–3 seconds)
            await Task.Delay(_random.Next(1500, 3000));
            return GeneratePrediction();
        }

        public async Task<PredictionApiResponse> PredictBreedAsync(string imagePath)
        {
            await Task.Delay(_random.Next(1500, 3000));

            if (!File.Exists(imagePath))
            {
                return new PredictionApiResponse { Success = false, Error = "Image file not found" };
            }

            return GeneratePrediction();
        }

        private PredictionApiResponse GeneratePrediction()
        {
            try
            {
                var pick = _breedData[_random.Next(_breedData.Length)];
                var confidence = pick.MinConf + _random.NextDouble() * (pick.MaxConf - pick.MinConf);

                _logger.LogInformation("Mock prediction: {Breed} ({Type}) — {Confidence:F1}%",
                    pick.Breed, pick.Type, confidence);

                return new PredictionApiResponse
                {
                    Breed      = pick.Breed,
                    Confidence = (decimal)Math.Round(confidence, 1),
                    Success    = true
                };
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error in mock prediction service");
                return new PredictionApiResponse { Success = false, Error = "Prediction service error" };
            }
        }
    }
}
