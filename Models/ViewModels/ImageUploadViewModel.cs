using System.ComponentModel.DataAnnotations;

namespace NandiVision.Models.ViewModels
{
    public class ImageUploadViewModel
    {
        // No [Required] here — validated manually in controller to avoid IFormFile binding issues
        [Display(Name = "Animal Image")]
        public IFormFile? ImageFile { get; set; }
        
        public string? ImagePreviewUrl { get; set; }
    }
}