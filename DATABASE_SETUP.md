# NandiVision Database Setup Documentation

## Database Schema Overview

The NandiVision application uses Entity Framework Core with SQL Server and follows Code First approach.

### Database Tables Created

#### 1. Identity Tables (ASP.NET Core Identity)
- **AspNetUsers** - User accounts with custom fields (Name, CreatedAt)
- **AspNetRoles** - User roles (Admin, User)
- **AspNetUserRoles** - User-Role relationships
- **AspNetUserClaims** - User claims
- **AspNetRoleClaims** - Role claims
- **AspNetUserLogins** - External login providers
- **AspNetUserTokens** - User tokens

#### 2. Application Tables
- **BreedPredictions** - Stores AI prediction results
  - Id (Primary Key)
  - UserId (Foreign Key to AspNetUsers)
  - ImagePath (Path to uploaded image)
  - PredictedBreed (AI prediction result)
  - ConfidenceScore (Prediction confidence 0-100%)
  - CreatedAt (Timestamp)

- **BreedInfos** - Breed information database
  - Id (Primary Key)
  - BreedName (Breed name)
  - Description (Breed description)
  - Origin (Geographic origin)
  - Characteristics (Physical characteristics)
  - CreatedAt (Timestamp)

### Database Relationships

```
AspNetUsers (1) -----> (Many) BreedPredictions
BreedInfos (Independent table for reference data)
```

### Seeded Data

#### Default Admin Account
- **Email**: admin@nandivision.com
- **Password**: Admin@123
- **Role**: Admin

#### Roles
- Admin
- User

#### Breed Information (Pre-populated)
1. **Murrah** (Buffalo)
   - Origin: Punjab and Haryana, India
   - High milk yield breed

2. **Gir** (Cattle)
   - Origin: Gir forests of Gujarat, India
   - Heat tolerant zebu breed

3. **Sahiwal** (Cattle)
   - Origin: Punjab region, Pakistan and India
   - Good milk production

4. **Red Sindhi** (Cattle)
   - Origin: Sindh province, Pakistan
   - Adaptable to hot climate

5. **Tharparkar** (Cattle)
   - Origin: Thar Desert region
   - Dual purpose breed

### Repository Pattern Implementation

The application implements Repository pattern for data access:

#### IBreedPredictionRepository
- AddAsync() - Add new prediction
- GetByUserIdAsync() - Get user's predictions
- GetAllAsync() - Get all predictions (Admin)
- GetTotalCountAsync() - Statistics
- GetBreedStatisticsAsync() - Breed distribution

#### IBreedInfoRepository
- GetAllAsync() - Get all breeds
- GetByBreedNameAsync() - Find breed by name
- AddAsync() - Add new breed (Admin)
- UpdateAsync() - Update breed info (Admin)

### Migration Commands

```bash
# Create migration
dotnet ef migrations add InitialCreate

# Apply migration
dotnet ef database update

# List migrations
dotnet ef migrations list

# Remove last migration (if needed)
dotnet ef migrations remove
```

### Connection String

```json
{
  "ConnectionStrings": {
    "DefaultConnection": "Server=(localdb)\\mssqllocaldb;Database=NandiVisionDb;Trusted_Connection=true;MultipleActiveResultSets=true"
  }
}
```

### Database Constraints

- **BreedPredictions.PredictedBreed**: Required, Max 100 chars
- **BreedPredictions.ImagePath**: Required, Max 500 chars
- **BreedPredictions.ConfidenceScore**: Decimal(5,2) - 0.00 to 100.00
- **BreedInfos.BreedName**: Required, Max 100 chars, Unique
- **ApplicationUser.Email**: Required, Unique

### Performance Considerations

- Indexes on foreign keys (UserId in BreedPredictions)
- Indexes on email fields for fast user lookup
- Proper navigation properties for efficient joins

### Security Features

- Password hashing via ASP.NET Identity
- Role-based authorization
- Foreign key constraints for data integrity
- Input validation attributes on models