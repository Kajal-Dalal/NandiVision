using Microsoft.AspNetCore.Identity.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore;
using NandiVision.Models;

namespace NandiVision.Data
{
    public class ApplicationDbContext : IdentityDbContext<ApplicationUser>
    {
        public ApplicationDbContext(DbContextOptions<ApplicationDbContext> options)
            : base(options)
        {
        }

        public DbSet<BreedPrediction> BreedPredictions { get; set; }
        public DbSet<BreedInfo> BreedInfos { get; set; }

        protected override void OnModelCreating(ModelBuilder builder)
        {
            base.OnModelCreating(builder);

            // Configure BreedPrediction entity
            builder.Entity<BreedPrediction>(entity =>
            {
                entity.HasKey(e => e.Id);
                entity.Property(e => e.PredictedBreed).IsRequired().HasMaxLength(100);
                entity.Property(e => e.ImagePath).IsRequired().HasMaxLength(500);
                entity.Property(e => e.ConfidenceScore).HasColumnType("decimal(5,2)");
                entity.HasOne(e => e.User)
                      .WithMany()
                      .HasForeignKey(e => e.UserId)
                      .OnDelete(DeleteBehavior.Cascade);
            });

            // Configure BreedInfo entity
            builder.Entity<BreedInfo>(entity =>
            {
                entity.HasKey(e => e.Id);
                entity.Property(e => e.BreedName).IsRequired().HasMaxLength(100);
                entity.Property(e => e.Description).HasMaxLength(1000);
                entity.Property(e => e.Origin).HasMaxLength(200);
                entity.Property(e => e.Characteristics).HasMaxLength(1000);
            });
        }
    }
}