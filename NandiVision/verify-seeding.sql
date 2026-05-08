-- Verify NandiVision Database Seeding
USE NandiVisionDb;

-- Check if roles exist
SELECT 'Roles' as TableName, COUNT(*) as RecordCount FROM AspNetRoles;

-- Check if default admin exists
SELECT 'Users' as TableName, COUNT(*) as RecordCount FROM AspNetUsers;

-- Check if breed info is seeded
SELECT 'BreedInfos' as TableName, COUNT(*) as RecordCount FROM BreedInfos;

-- Show breed names
SELECT BreedName FROM BreedInfos ORDER BY BreedName;