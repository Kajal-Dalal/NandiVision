using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Identity;
using Microsoft.AspNetCore.Mvc;
using NandiVision.Models;
using NandiVision.Models.ViewModels;
using NandiVision.Services;
using NandiVision.Repositories;

namespace NandiVision.Controllers
{
    [Authorize]
    public class PredictionController : Controller
    {
        private readonly IFileService _fileService;
        private readonly IPredictionService _predictionService;
        private readonly IBreedPredictionRepository _predictionRepository;
        private readonly IBreedInfoRepository _breedInfoRepository;
        private readonly UserManager<ApplicationUser> _userManager;
        private readonly ILogger<PredictionController> _logger;
        private readonly IDashboardNotificationService _notificationService;

        public PredictionController(
            IFileService fileService,
            IPredictionService predictionService,
            IBreedPredictionRepository predictionRepository,
            IBreedInfoRepository breedInfoRepository,
            UserManager<ApplicationUser> userManager,
            ILogger<PredictionController> logger,
            IDashboardNotificationService notificationService)
        {
            _fileService = fileService;
            _predictionService = predictionService;
            _predictionRepository = predictionRepository;
            _breedInfoRepository = breedInfoRepository;
            _userManager = userManager;
            _logger = logger;
            _notificationService = notificationService;
        }

        [HttpGet]
        public IActionResult Upload()
        {
            var model = new ImageUploadViewModel();
            return View(model);
        }

        [HttpPost]
        [ValidateAntiForgeryToken]
        public async Task<IActionResult> Upload(ImageUploadViewModel model)
        {
            if (!ModelState.IsValid)
            {
                return View(model);
            }

            try
            {
                // Validate file
                if (model.ImageFile == null || model.ImageFile.Length == 0)
                {
                    ModelState.AddModelError("ImageFile", "Please select an image file.");
                    return View(model);
                }

                if (!_fileService.IsValidImageFile(model.ImageFile))
                {
                    ModelState.AddModelError("ImageFile", "Please select a valid image file (JPG, JPEG, PNG).");
                    return View(model);
                }

                if (!_fileService.IsValidFileSize(model.ImageFile))
                {
                    ModelState.AddModelError("ImageFile", "File size must be less than 5MB.");
                    return View(model);
                }

                // Save image
                var imagePath = await _fileService.SaveImageAsync(model.ImageFile);
                _logger.LogInformation($"Image saved successfully: {imagePath}");

                // Get AI prediction
                var predictionResult = await _predictionService.PredictBreedAsync(model.ImageFile);

                if (!predictionResult.Success)
                {
                    // Delete the uploaded file if prediction fails
                    _fileService.DeleteImage(imagePath);
                    
                    ModelState.AddModelError(string.Empty, predictionResult.Error ?? "Failed to process image. Please try again.");
                    return View(model);
                }

                // Save prediction to database
                var user = await _userManager.GetUserAsync(User);
                var prediction = new BreedPrediction
                {
                    UserId = user!.Id,
                    ImagePath = imagePath,
                    PredictedBreed = predictionResult.Breed,
                    ConfidenceScore = predictionResult.Confidence,
                    CreatedAt = DateTime.UtcNow
                };

                await _predictionRepository.AddAsync(prediction);
                _logger.LogInformation($"Prediction saved: {predictionResult.Breed} with {predictionResult.Confidence}% confidence");

                // Send real-time notification
                await _notificationService.NotifyNewPredictionAsync(user.Id, new
                {
                    id = prediction.Id,
                    breed = prediction.PredictedBreed,
                    confidence = prediction.ConfidenceScore,
                    imagePath = prediction.ImagePath,
                    timestamp = prediction.CreatedAt
                });

                // Redirect to result page
                return RedirectToAction("Result", new { id = prediction.Id });
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error processing image upload");
                ModelState.AddModelError(string.Empty, "An error occurred while processing your image. Please try again.");
                return View(model);
            }
        }

        [HttpGet]
        public async Task<IActionResult> Result(int id)
        {
            var prediction = await _predictionRepository.GetByIdAsync(id);
            
            if (prediction == null)
            {
                return NotFound();
            }

            // Check if user owns this prediction or is admin
            var user = await _userManager.GetUserAsync(User);
            if (prediction.UserId != user!.Id && !User.IsInRole("Admin"))
            {
                return Forbid();
            }

            // Get breed information
            var breedInfo = await _breedInfoRepository.GetByBreedNameAsync(prediction.PredictedBreed);

            var model = new PredictionResultViewModel
            {
                PredictedBreed = prediction.PredictedBreed,
                ConfidenceScore = prediction.ConfidenceScore,
                ImagePath = prediction.ImagePath,
                PredictionTime = prediction.CreatedAt,
                BreedDetails = breedInfo
            };

            return View(model);
        }

        [HttpGet]
        public async Task<IActionResult> History()
        {
            var user = await _userManager.GetUserAsync(User);
            var predictions = await _predictionRepository.GetByUserIdAsync(user!.Id);
            
            return View(predictions);
        }

        [HttpPost]
        [ValidateAntiForgeryToken]
        public async Task<IActionResult> DeletePrediction(int id)
        {
            var prediction = await _predictionRepository.GetByIdAsync(id);
            
            if (prediction == null)
            {
                return NotFound();
            }

            // Check if user owns this prediction or is admin
            var user = await _userManager.GetUserAsync(User);
            if (prediction.UserId != user!.Id && !User.IsInRole("Admin"))
            {
                return Forbid();
            }

            // Delete image file
            _fileService.DeleteImage(prediction.ImagePath);

            // Delete from database
            await _predictionRepository.DeleteAsync(id);

            TempData["Message"] = "Prediction deleted successfully.";
            return RedirectToAction("History");
        }
    }
}