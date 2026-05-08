using Microsoft.AspNetCore.Identity;
using NandiVision.Models;

namespace NandiVision.Data
{
    public static class DbSeeder
    {
        public static async Task SeedAsync(IServiceProvider serviceProvider)
        {
            using var scope = serviceProvider.CreateScope();
            var roleManager = scope.ServiceProvider.GetRequiredService<RoleManager<IdentityRole>>();
            var userManager = scope.ServiceProvider.GetRequiredService<UserManager<ApplicationUser>>();
            var context = scope.ServiceProvider.GetRequiredService<ApplicationDbContext>();

            // Ensure database is created
            await context.Database.EnsureCreatedAsync();

            // Seed Roles
            await SeedRolesAsync(roleManager);

            // Seed Default Admin
            await SeedDefaultAdminAsync(userManager);

            // Seed Breed Information
            await SeedBreedInfoAsync(context);
        }

        private static async Task SeedRolesAsync(RoleManager<IdentityRole> roleManager)
        {
            string[] roles = { "Admin", "User" };

            foreach (var role in roles)
            {
                if (!await roleManager.RoleExistsAsync(role))
                {
                    await roleManager.CreateAsync(new IdentityRole(role));
                }
            }
        }

        private static async Task SeedDefaultAdminAsync(UserManager<ApplicationUser> userManager)
        {
            var adminEmail = "admin@nandivision.com";
            var adminUser = await userManager.FindByEmailAsync(adminEmail);

            if (adminUser == null)
            {
                adminUser = new ApplicationUser
                {
                    UserName = adminEmail,
                    Email = adminEmail,
                    Name = "System Administrator",
                    EmailConfirmed = true,
                    CreatedAt = DateTime.UtcNow
                };

                var result = await userManager.CreateAsync(adminUser, "Admin@123");
                
                if (result.Succeeded)
                {
                    await userManager.AddToRoleAsync(adminUser, "Admin");
                }
            }
        }

        private static async Task SeedBreedInfoAsync(ApplicationDbContext context)
        {
            if (!context.BreedInfos.Any())
            {
                var breeds = new List<BreedInfo>
                {
                    new BreedInfo
                    {
                        BreedName = "Murrah",
                        Description = "Murrah is a breed of water buffalo mainly kept for milk production. It originates from Punjab and Haryana states of India.",
                        Origin = "Punjab and Haryana, India",
                        Characteristics = "Black coat, curled horns, high milk yield (12-18 liters/day), docile temperament"
                    },
                    new BreedInfo
                    {
                        BreedName = "Gir",
                        Description = "The Gir or Gyr is one of the principal Zebu breeds originating in India. It has been used locally in the improvement of other breeds.",
                        Origin = "Gir forests of Gujarat, India",
                        Characteristics = "Reddish-brown and white patches, lyre-shaped horns, heat tolerance, disease resistance"
                    },
                    new BreedInfo
                    {
                        BreedName = "Sahiwal",
                        Description = "The Sahiwal is a breed of zebu cattle from the Punjab region of Pakistan and India, named after the Sahiwal district.",
                        Origin = "Punjab region, Pakistan and India",
                        Characteristics = "Reddish-brown color, loose skin, good milk production, heat tolerance"
                    },
                    new BreedInfo
                    {
                        BreedName = "Red Sindhi",
                        Description = "Red Sindhi cattle are a dairy breed of zebu cattle. They are red in color, and are bred mainly for milk production.",
                        Origin = "Sindh province, Pakistan",
                        Characteristics = "Red color, compact body, good milk yield, adaptable to hot climate"
                    },
                    new BreedInfo
                    {
                        BreedName = "Tharparkar",
                        Description = "The Tharparkar is a breed of zebu cattle. The breed is named after the Thar Desert and Parkar tehsil in Sindh province.",
                        Origin = "Thar Desert region, Pakistan and India",
                        Characteristics = "White to light grey color, medium size, dual purpose (milk and draft), drought resistant"
                    }
                };

                context.BreedInfos.AddRange(breeds);
                await context.SaveChangesAsync();
            }
        }
    }
}