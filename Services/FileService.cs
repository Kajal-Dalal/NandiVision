namespace NandiVision.Services
{
    public class FileService : IFileService
    {
        private readonly IConfiguration _configuration;
        private readonly IWebHostEnvironment _environment;
        private readonly ILogger<FileService> _logger;

        public FileService(IConfiguration configuration, IWebHostEnvironment environment, ILogger<FileService> logger)
        {
            _configuration = configuration;
            _environment = environment;
            _logger = logger;
        }

        public async Task<string> SaveImageAsync(IFormFile imageFile)
        {
            try
            {
                var uploadPath = _configuration["FileUploadSettings:UploadPath"] ?? "wwwroot/uploads";
                var fullUploadPath = Path.Combine(_environment.ContentRootPath, uploadPath);
                
                // Create directory if it doesn't exist
                if (!Directory.Exists(fullUploadPath))
                {
                    Directory.CreateDirectory(fullUploadPath);
                }

                // Generate unique filename
                var fileName = $"{Guid.NewGuid()}_{Path.GetFileName(imageFile.FileName)}";
                var filePath = Path.Combine(fullUploadPath, fileName);

                // Save file
                using (var stream = new FileStream(filePath, FileMode.Create))
                {
                    await imageFile.CopyToAsync(stream);
                }

                // Return relative path for web access
                return $"/uploads/{fileName}";
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error saving image file");
                throw;
            }
        }

        public bool IsValidImageFile(IFormFile file)
        {
            if (file == null || file.Length == 0)
                return false;

            var allowedExtensions = _configuration.GetSection("FileUploadSettings:AllowedExtensions").Get<string[]>() 
                                  ?? new[] { ".jpg", ".jpeg", ".png", ".webp" };

            var fileExtension = Path.GetExtension(file.FileName).ToLowerInvariant();

            // Accept if extension matches OR if content type is an image
            var extensionOk = allowedExtensions.Contains(fileExtension);
            var mimeOk = file.ContentType.StartsWith("image/", StringComparison.OrdinalIgnoreCase);

            return extensionOk || mimeOk;
        }

        public bool IsValidFileSize(IFormFile file)
        {
            if (file == null)
                return false;

            var maxSizeBytes = _configuration.GetValue<long>("FileUploadSettings:MaxFileSizeBytes");
            return file.Length <= maxSizeBytes;
        }

        public void DeleteImage(string imagePath)
        {
            try
            {
                var fullPath = Path.Combine(_environment.WebRootPath, imagePath.TrimStart('/'));
                if (File.Exists(fullPath))
                {
                    File.Delete(fullPath);
                }
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, $"Error deleting image: {imagePath}");
            }
        }
    }
}