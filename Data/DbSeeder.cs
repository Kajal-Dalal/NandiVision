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
            // Seed admin account
            var adminEmail = "admin@nandivision.com";
            if (await userManager.FindByEmailAsync(adminEmail) == null)
            {
                var adminUser = new ApplicationUser
                {
                    UserName = adminEmail,
                    Email = adminEmail,
                    Name = "System Administrator",
                    EmailConfirmed = true,
                    CreatedAt = DateTime.UtcNow
                };
                var result = await userManager.CreateAsync(adminUser, "Admin@123");
                if (result.Succeeded)
                    await userManager.AddToRoleAsync(adminUser, "Admin");
            }

            // Seed default user account (aryandalal081@gmail.com)
            var userEmail = "aryandalal081@gmail.com";
            if (await userManager.FindByEmailAsync(userEmail) == null)
            {
                var defaultUser = new ApplicationUser
                {
                    UserName = userEmail,
                    Email = userEmail,
                    Name = "Aryan Dalal",
                    EmailConfirmed = true,
                    CreatedAt = DateTime.UtcNow
                };
                var result = await userManager.CreateAsync(defaultUser, "Aryan@123");
                if (result.Succeeded)
                    await userManager.AddToRoleAsync(defaultUser, "User");
            }
        }

        private static async Task SeedBreedInfoAsync(ApplicationDbContext context)
        {
            // Add any missing breeds (safe to run multiple times)
            var existing = context.BreedInfos.Select(b => b.BreedName).ToHashSet();

            var allBreeds = new List<BreedInfo>
            {
                // ── INTERNATIONAL CATTLE ───────────────────────────────────────────
                new BreedInfo { BreedName = "Holstein Friesian",
                    Description = "Holstein Friesian is the world's highest milk-producing dairy breed, originating from the Netherlands. Instantly recognisable by its bold black-and-white patchy coat.",
                    Origin = "Netherlands / Germany (now worldwide)",
                    Characteristics = "Black and white piebald coat, large frame, very high milk yield (25–40 L/day), docile temperament, prominent udder" },

                new BreedInfo { BreedName = "Jersey",
                    Description = "Jersey is a small, highly efficient dairy breed from the Channel Island of Jersey. Known for producing milk with the highest butterfat content among major dairy breeds.",
                    Origin = "Jersey, Channel Islands (UK)",
                    Characteristics = "Light fawn to dark brown coat, large expressive eyes, small frame, very high butterfat milk (5–6%), heat tolerant, efficient feed converter" },

                new BreedInfo { BreedName = "Hereford",
                    Description = "Hereford is a British beef breed known for its distinctive red body with a white face, belly, and legs. One of the most widely distributed beef breeds in the world.",
                    Origin = "Herefordshire, England",
                    Characteristics = "Red body with white face/belly/legs, medium-large frame, good temperament, excellent beef quality, adaptable to various climates" },

                new BreedInfo { BreedName = "Angus",
                    Description = "Aberdeen Angus is a Scottish beef breed famous for its solid black coat, polled (hornless) head, and exceptional marbled beef quality. Widely used in premium beef production.",
                    Origin = "Aberdeenshire and Angus, Scotland",
                    Characteristics = "Solid jet black coat, polled (no horns), compact muscular frame, excellent marbled beef, cold-hardy, good maternal instincts" },

                new BreedInfo { BreedName = "Simmental",
                    Description = "Simmental is a large dual-purpose breed from Switzerland, one of the oldest and most widely distributed cattle breeds. Known for its golden-red and white patchy coat.",
                    Origin = "Simme Valley, Switzerland",
                    Characteristics = "Golden-red/yellow with white patches, very large frame, dual purpose (milk and beef), good growth rate, adaptable" },

                new BreedInfo { BreedName = "Limousin",
                    Description = "Limousin is a French beef breed known for its golden-red/amber uniform coat, exceptional muscle development, and lean high-quality beef. Widely exported globally.",
                    Origin = "Limousin region, France",
                    Characteristics = "Golden-red to amber uniform coat, heavily muscled, lean beef, medium-large frame, good feed efficiency, adaptable" },

                new BreedInfo { BreedName = "Charolais",
                    Description = "Charolais is a large French beef breed known for its creamy white coat and exceptional muscle mass. One of the most important beef breeds in Europe and the Americas.",
                    Origin = "Charolles, Burgundy, France",
                    Characteristics = "Creamy white to pale yellow coat, very large muscular frame, excellent beef yield, fast growth rate, used widely in crossbreeding" },

                new BreedInfo { BreedName = "Brown Swiss",
                    Description = "Brown Swiss is one of the oldest dairy breeds, originating in the Swiss Alps. Known for its solid grey-brown coat, longevity, and high-protein milk suitable for cheese.",
                    Origin = "Canton of Schwyz, Switzerland",
                    Characteristics = "Solid grey-brown coat, medium-large frame, high-protein milk (good for cheese), long productive life, adaptable to harsh conditions" },

                new BreedInfo { BreedName = "Ayrshire",
                    Description = "Ayrshire is a Scottish dairy breed known for its red/brown and white patchy coat and efficient milk production. Well-suited to grazing and outdoor systems.",
                    Origin = "Ayrshire, Scotland",
                    Characteristics = "Red/brown and white patches, medium frame, good milk yield (15–20 L/day), efficient grazer, hardy, good udder conformation" },

                new BreedInfo { BreedName = "Guernsey",
                    Description = "Guernsey is a dairy breed from the Channel Islands known for its golden-fawn coat and rich golden milk high in beta-carotene and butterfat.",
                    Origin = "Guernsey, Channel Islands (UK)",
                    Characteristics = "Golden-fawn with white patches, medium frame, golden-coloured milk, high butterfat (4.5–5%), efficient feed converter, gentle temperament" },

                new BreedInfo { BreedName = "Shorthorn",
                    Description = "Shorthorn is a British dual-purpose breed that comes in red, white, or roan (mixed) colours. One of the oldest improved cattle breeds, widely used in crossbreeding.",
                    Origin = "Northeast England",
                    Characteristics = "Red, white, or roan coat, medium-large frame, dual purpose, short horns, good temperament, adaptable to various climates" },

                new BreedInfo { BreedName = "Brahman",
                    Description = "Brahman is an American zebu breed developed from Indian Bos indicus cattle. Known for its large hump, droopy ears, and exceptional heat and tick resistance.",
                    Origin = "United States (developed from Indian zebu)",
                    Characteristics = "Grey to white coat, large hump, droopy ears, loose skin, excellent heat and tick resistance, good beef quality, widely used in tropical crossbreeding" },

                new BreedInfo { BreedName = "Wagyu",
                    Description = "Wagyu (Japanese Black) is a Japanese beef breed famous for producing the world's most marbled beef. The name means 'Japanese cattle' and includes several strains.",
                    Origin = "Japan",
                    Characteristics = "Black or red coat, compact muscular frame, exceptional intramuscular fat marbling, premium beef quality, slow growth, high feed requirements" },

                new BreedInfo { BreedName = "Zebu",
                    Description = "Zebu (Bos indicus) is the generic term for humped cattle of South Asian and African origin. Highly adapted to tropical climates with heat and disease resistance.",
                    Origin = "South Asia and Africa",
                    Characteristics = "White to grey coat, prominent hump, large dewlap, heat and tick resistant, adaptable to poor nutrition, used as draught and beef animal" },

                // ── INTERNATIONAL BUFFALOES ────────────────────────────────────────
                new BreedInfo { BreedName = "Mediterranean Buffalo",
                    Description = "Mediterranean Buffalo (Italian Buffalo) is a river-type buffalo breed raised primarily in Italy for mozzarella di bufala cheese production. Dark grey with a large frame.",
                    Origin = "Southern Italy (Campania region)",
                    Characteristics = "Dark grey coat, large frame, high milk yield (8–12 L/day), very high butterfat (8–9%), used exclusively for mozzarella cheese production" },

                new BreedInfo { BreedName = "Carabao",
                    Description = "Carabao is the national animal of the Philippines, a swamp-type water buffalo used for agricultural work and milk production. Smaller and greyer than river buffaloes.",
                    Origin = "Philippines and Southeast Asia",
                    Characteristics = "Grey coat, smaller frame than river buffaloes, wide curved horns, excellent draught ability, moderate milk yield, adapted to tropical wetlands" },

                new BreedInfo { BreedName = "Swamp Buffalo",
                    Description = "Swamp Buffalo is a type of water buffalo found across Southeast Asia, used primarily for rice paddy cultivation. Stockier and shorter than river-type buffaloes.",
                    Origin = "Southeast Asia (Thailand, Vietnam, Cambodia, Myanmar)",
                    Characteristics = "Grey-black coat, stocky build, wide backward-curving horns, short legs, excellent draught ability in wet conditions, low milk yield" },

                // ── INDIAN BUFFALOES ───────────────────────────────────────────────
                new BreedInfo { BreedName = "Murrah",
                    Description = "Murrah is the world's highest milk-producing buffalo breed, originating from Haryana and Punjab. Known for its jet-black coat and tightly curled horns.",
                    Origin = "Haryana and Punjab, India",
                    Characteristics = "Jet black coat, tightly curled horns, high milk yield (12–18 L/day), docile temperament, wedge-shaped body" },

                new BreedInfo { BreedName = "Nili-Ravi",
                    Description = "Nili-Ravi is the most important buffalo breed of Pakistan, known for its high milk production and distinctive white markings on a black body.",
                    Origin = "Punjab, Pakistan (Sutlej and Ravi river valleys)",
                    Characteristics = "Black body with white forehead blaze, white legs and tail tip, large frame, high milk yield (10–16 L/day), wall eyes common" },

                new BreedInfo { BreedName = "Jaffarabadi",
                    Description = "Jaffarabadi is the heaviest Indian buffalo breed, named after Jaffarabad in Gujarat. Bulls can weigh over 1000 kg. Known for massive downward-curving horns.",
                    Origin = "Gir forest region, Gujarat, India",
                    Characteristics = "Dark grey to black coat, massive downward-curving horns, very large frame, good milk yield (8–12 L/day), heavy build" },

                new BreedInfo { BreedName = "Surti",
                    Description = "Surti buffalo is a medium-sized dairy breed from Gujarat, known for its rust-brown to grey coat and sickle-shaped horns.",
                    Origin = "Vadodara and Surat districts, Gujarat, India",
                    Characteristics = "Rust-brown to grey coat, sickle-shaped horns, medium frame, moderate milk yield (6–10 L/day), good butterfat content" },

                new BreedInfo { BreedName = "Mehsana",
                    Description = "Mehsana buffalo is a crossbreed between Murrah and Surti, developed in Mehsana district of Gujarat. It combines high milk yield with adaptability.",
                    Origin = "Mehsana district, Gujarat, India",
                    Characteristics = "Grey-black coat, less curled horns than Murrah, medium-large frame, high milk yield (10–15 L/day)" },

                new BreedInfo { BreedName = "Bhadawari",
                    Description = "Bhadawari buffalo is unique for its copper-brown coat and extremely high butterfat content (up to 13%) in milk, the highest among all buffalo breeds.",
                    Origin = "Agra and Etawah districts, Uttar Pradesh, India",
                    Characteristics = "Copper-brown to reddish coat, light-coloured chevron on neck, medium frame, very high butterfat milk (8–13%)" },

                new BreedInfo { BreedName = "Nagpuri",
                    Description = "Nagpuri (Vidarbha) buffalo is a draught and dairy breed from Maharashtra, known for its long flat horns that extend outward and backward.",
                    Origin = "Vidarbha region, Maharashtra, India",
                    Characteristics = "Black coat, long flat outward-extending horns, medium frame, moderate milk yield (5–8 L/day), good draught ability" },

                new BreedInfo { BreedName = "Pandharpuri",
                    Description = "Pandharpuri buffalo from Maharashtra is famous for its extremely long sword-shaped horns, sometimes reaching 1.5 metres tip to tip.",
                    Origin = "Solapur and Kolhapur districts, Maharashtra, India",
                    Characteristics = "Black coat, very long sword-shaped horns (up to 1.5m), tall frame, moderate milk yield (6–9 L/day)" },

                new BreedInfo { BreedName = "Toda",
                    Description = "Toda buffalo is a semi-wild breed maintained by the Toda tribe of the Nilgiri Hills. It is stocky, dark grey, and adapted to high-altitude grasslands.",
                    Origin = "Nilgiri Hills, Tamil Nadu, India",
                    Characteristics = "Dark grey coat, stocky build, short curved horns, adapted to high altitude, moderate milk yield, semi-wild temperament" },

                new BreedInfo { BreedName = "Chilika",
                    Description = "Chilika buffalo is a swamp-type breed from Odisha, adapted to the marshy wetlands around Chilika Lake. Smaller than river buffaloes.",
                    Origin = "Chilika Lake region, Odisha, India",
                    Characteristics = "Grey coat, smaller frame, adapted to swampy terrain, moderate milk yield, good disease resistance" },

                // ── CATTLE ────────────────────────────────────────────────────────
                new BreedInfo { BreedName = "Gir",
                    Description = "Gir is one of India's principal Zebu dairy breeds, known for its distinctive domed forehead, pendulous ears, and reddish-brown coat with white patches.",
                    Origin = "Gir forests of Gujarat, India",
                    Characteristics = "Reddish-brown with white patches, domed forehead, long pendulous ears, lyre-shaped horns, high milk yield (8–12 L/day), heat tolerant" },

                new BreedInfo { BreedName = "Sahiwal",
                    Description = "Sahiwal is one of the best dairy breeds of zebu cattle, known for its reddish-brown uniform coat, loose skin, and high milk production in tropical conditions.",
                    Origin = "Montgomery (Sahiwal) district, Punjab, Pakistan",
                    Characteristics = "Reddish-brown uniform coat, loose skin, short horns, high milk yield (8–14 L/day), heat and tick resistant" },

                new BreedInfo { BreedName = "Red Sindhi",
                    Description = "Red Sindhi is a deep brick-red dairy breed from Sindh, Pakistan. It is highly adaptable to hot humid climates and resistant to tropical diseases.",
                    Origin = "Sindh province, Pakistan",
                    Characteristics = "Deep brick-red coat, compact body, short curved horns, good milk yield (6–10 L/day), excellent heat and disease tolerance" },

                new BreedInfo { BreedName = "Tharparkar",
                    Description = "Tharparkar is a dual-purpose (milk and draft) white cattle breed from the Thar Desert, known for its drought resistance and ability to thrive on sparse vegetation.",
                    Origin = "Thar Desert, Sindh (Pakistan) and Rajasthan (India)",
                    Characteristics = "White to light grey coat, medium frame, lyre-shaped horns, dual purpose, drought resistant, moderate milk yield (5–8 L/day)" },

                new BreedInfo { BreedName = "Kankrej",
                    Description = "Kankrej is a powerful dual-purpose breed from Gujarat, known for its steel-grey coat, lyre-shaped horns, and fast walking pace. Highly valued as a draught animal.",
                    Origin = "Rann of Kutch, Gujarat, India",
                    Characteristics = "Steel grey coat with dark markings, lyre-shaped horns, large frame, fast gait, good milk yield (5–8 L/day), excellent draught ability" },

                new BreedInfo { BreedName = "Ongole",
                    Description = "Ongole (Nellore) is a large white zebu breed from Andhra Pradesh, famous worldwide for its massive frame, large hump, and heat tolerance. Widely exported to Brazil.",
                    Origin = "Ongole region, Andhra Pradesh, India",
                    Characteristics = "White to grey-white coat, massive frame, large hump, long face, moderate milk yield, excellent heat tolerance, popular for beef worldwide" },

                new BreedInfo { BreedName = "Hariana",
                    Description = "Hariana is a fine-boned white dual-purpose breed from Haryana, known for its speed and agility. Bulls are prized for agricultural work.",
                    Origin = "Haryana and western Uttar Pradesh, India",
                    Characteristics = "White coat, fine bone structure, medium frame, fast and agile, moderate milk yield (4–7 L/day), good draught ability" },

                new BreedInfo { BreedName = "Rathi",
                    Description = "Rathi is a dairy breed from Rajasthan, considered a natural cross between Sahiwal, Tharparkar, and Dhanni breeds. Known for good milk production in arid conditions.",
                    Origin = "Bikaner and Ganganagar districts, Rajasthan, India",
                    Characteristics = "Light fawn to brown coat, medium frame, moderate milk yield (6–9 L/day), adapted to arid conditions, good heat tolerance" },

                new BreedInfo { BreedName = "Deoni",
                    Description = "Deoni is a dual-purpose piebald (black/white or brown/white patched) breed from Karnataka and Maharashtra, known for its distinctive colour pattern.",
                    Origin = "Latur and Osmanabad districts, Karnataka/Maharashtra, India",
                    Characteristics = "White with black or brown patches (piebald), medium-large frame, moderate milk yield (4–7 L/day), good draught ability" },

                new BreedInfo { BreedName = "Hallikar",
                    Description = "Hallikar is a famous draught breed from Karnataka, known for its speed, endurance, and distinctive long upward-curving horns. One of the oldest Indian breeds.",
                    Origin = "Mysore and Tumkur districts, Karnataka, India",
                    Characteristics = "Grey coat, long upward-curving horns, athletic build, excellent draught ability, moderate milk yield, high endurance" },

                new BreedInfo { BreedName = "Amrit Mahal",
                    Description = "Amrit Mahal is a powerful draught breed from Karnataka, historically maintained by royal households. Known for its dark grey muscular body and aggressive temperament.",
                    Origin = "Karnataka, India",
                    Characteristics = "Dark grey muscular coat, medium-large frame, strong build, excellent draught ability, low milk yield, energetic temperament" },

                new BreedInfo { BreedName = "Khillari",
                    Description = "Khillari is a compact, hardy draught breed from Maharashtra and Karnataka, known for its grey-white coat, short horns, and exceptional endurance on rough terrain.",
                    Origin = "Sholapur and Satara districts, Maharashtra, India",
                    Characteristics = "Grey-white compact coat, short curved horns, muscular build, excellent draught ability, low milk yield, very hardy" },

                new BreedInfo { BreedName = "Nimari",
                    Description = "Nimari cattle from Madhya Pradesh are a reddish-brown dual-purpose breed, considered a natural cross between Gir and Khillari.",
                    Origin = "Nimar region, Madhya Pradesh, India",
                    Characteristics = "Reddish-brown coat, medium frame, moderate milk yield (4–6 L/day), good draught ability, heat tolerant" },

                new BreedInfo { BreedName = "Vechur",
                    Description = "Vechur is the world's smallest cattle breed, native to Kerala. Despite its tiny size, it produces milk with high medicinal value and is extremely disease resistant.",
                    Origin = "Vechur village, Kottayam district, Kerala, India",
                    Characteristics = "Reddish-brown to black coat, very small frame (height ~87cm), short horns, low milk yield but high medicinal value, critically rare breed" },
            };

            foreach (var breed in allBreeds)
            {
                if (!existing.Contains(breed.BreedName))
                {
                    breed.CreatedAt = DateTime.UtcNow;
                    context.BreedInfos.Add(breed);
                }
            }

            await context.SaveChangesAsync();
        }
    }
}