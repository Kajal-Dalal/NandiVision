using System.ComponentModel.DataAnnotations;

namespace NandiVision.Models.ViewModels
{
    public class ImageUploadViewModel
    {
        [Required(ErrorMessage = "Please select an image file")]
        [Display(Name = "Animal Image")]
        public IFormFile? ImageFile { get; set; }
        
        public string? ImagePreviewUrl { get; set; }
    }
}