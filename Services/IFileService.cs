namespace NandiVision.Services
{
    public interface IFileService
    {
        Task<string> SaveImageAsync(IFormFile imageFile);
        bool IsValidImageFile(IFormFile file);
        bool IsValidFileSize(IFormFile file);
        void DeleteImage(string imagePath);
    }
}