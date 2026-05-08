using System.ComponentModel.DataAnnotations;

namespace NandiVision.Models
{
    public class BreedInfo
    {
        public int Id { get; set; }
        
        [Required]
        [StringLength(100)]
        public string BreedName { get; set; } = string.Empty;
        
        [StringLength(1000)]
        public string? Description { get; set; }
        
        [StringLength(200)]
        public string? Origin { get; set; }
        
        [StringLength(1000)]
        public string? Characteristics { get; set; }
        
        public DateTime CreatedAt { get; set; } = DateTime.UtcNow;
    }
}