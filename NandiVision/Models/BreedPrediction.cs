using System.ComponentModel.DataAnnotations;

namespace NandiVision.Models
{
    public class BreedPrediction
    {
        public int Id { get; set; }
        
        [Required]
        public string UserId { get; set; } = string.Empty;
        
        [Required]
        [StringLength(500)]
        public string ImagePath { get; set; } = string.Empty;
        
        [Required]
        [StringLength(100)]
        public string PredictedBreed { get; set; } = string.Empty;
        
        [Range(0, 100)]
        public decimal ConfidenceScore { get; set; }
        
        public DateTime CreatedAt { get; set; } = DateTime.UtcNow;
        
        // Navigation property
        public virtual ApplicationUser? User { get; set; }
    }
}