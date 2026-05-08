# NandiVision AI API Integration Documentation

## Overview

Step 5 implements the complete AI API integration with a Python FastAPI service and enhanced ASP.NET Core application that can seamlessly switch between real AI predictions and mock predictions for testing.

## Architecture

```
┌─────────────────┐    HTTP/REST    ┌──────────────────┐
│   ASP.NET Core  │ ──────────────► │   Python FastAPI │
│   Web App       │                 │   AI Service     │
│                 │ ◄────────────── │                  │
└─────────────────┘    JSON Response └──────────────────┘
        │                                    │
        │                                    │
        ▼                                    ▼
┌─────────────────┐                ┌──────────────────┐
│   SQL Server    │                │   AI Model       │
│   Database      │                │   (PyTorch)      │
└─────────────────┘                └──────────────────┘
```

## Components Implemented

### 1. Python FastAPI Service (`AI_API/`)

#### Core Files:
- **`main.py`**: Main FastAPI application with all endpoints
- **`requirements.txt`**: Python dependencies
- **`start_api.py`**: Startup script with dependency checking
- **`test_api.py`**: Comprehensive API testing script
- **`Dockerfile`**: Container configuration for deployment

#### Key Features:
- **Health Check Endpoint** (`/health`): Service status monitoring
- **Prediction Endpoint** (`/predict`): Image-based breed prediction
- **Breeds Endpoint** (`/breeds`): Supported breed information
- **Batch Prediction** (`/predict-batch`): Multiple image processing
- **Model Info** (`/model-info`): AI model details
- **Auto Documentation** (`/docs`): Interactive API documentation

#### Supported Breeds:
```python
BREED_CLASSES = [
    "Murrah",           # Buffalo breed
    "Nili-Ravi",        # Buffalo breed  
    "Surti",            # Buffalo breed
    "Gir",              # Cattle breed
    "Sahiwal",          # Cattle breed
    "Red Sindhi",       # Cattle breed
    "Tharparkar",       # Cattle breed
    "Kankrej",          # Cattle breed
    "Ongole",           # Cattle breed
    "Hariana"           # Cattle breed
]
```

#### API Response Format:
```json
{
    "breed": "Murrah",
    "confidence": 87.5,
    "success": true,
    "error": null
}
```

### 2. Enhanced ASP.NET Core Services

#### Service Architecture:
```
IPredictionService
├── HybridPredictionService (Main)
│   ├── PredictionService (Real AI API)
│   └── MockPredictionService (Fallback)
└── IApiHealthService
    └── ApiHealthService (Health Monitoring)
```

#### Key Services:

**HybridPredictionService**:
- Automatically switches between real AI API and mock service
- Health check integration for intelligent fallback
- Configuration-driven service selection
- Comprehensive error handling and logging

**Enhanced PredictionService**:
- Robust HTTP client with proper timeout handling
- Health check validation before API calls
- Detailed error parsing and user-friendly messages
- Content type detection and proper headers

**ApiHealthService**:
- Real-time API health monitoring
- Response time measurement
- Cached status with configurable timeout
- Model loading status verification

### 3. Admin Dashboard Integration

#### New Admin Features:
- **AI API Status Page**: Real-time monitoring dashboard
- **Health Check Testing**: Manual connection testing
- **Configuration Display**: Current API settings
- **Endpoint Testing**: Direct links to API endpoints
- **Auto-refresh Status**: Live status updates every 30 seconds

#### Admin Controller Enhancements:
```csharp
[Authorize(Roles = "Admin")]
public class AdminController : Controller
{
    // API Status monitoring
    public async Task<IActionResult> ApiStatus()
    
    // Manual connection testing
    [HttpPost]
    public async Task<IActionResult> TestApiConnection()
    
    // JSON status for AJAX updates
    public async Task<JsonResult> GetApiStatusJson()
}
```

### 4. Configuration Management

#### Enhanced appsettings.json:
```json
{
  "AIApiSettings": {
    "BaseUrl": "http://localhost:8000",
    "PredictEndpoint": "/predict",
    "TimeoutSeconds": 30,
    "UseMockService": false,
    "EnableFallback": true
  }
}
```

#### Configuration Options:
- **BaseUrl**: AI API server address
- **TimeoutSeconds**: Request timeout configuration
- **UseMockService**: Force mock service usage (testing)
- **EnableFallback**: Enable automatic fallback to mock service

### 5. Startup Scripts

#### PowerShell Automation:
- **`start-ai-api.ps1`**: AI API server startup with Python environment setup
- **`start-webapp.ps1`**: Web application startup with database migration
- **`start-full-system.ps1`**: Complete system startup in separate windows

#### Features:
- Prerequisite checking (Python, .NET)
- Virtual environment management
- Dependency installation
- Process management
- Graceful shutdown handling

## Installation & Setup

### Prerequisites:
- Python 3.8+ with pip
- .NET 8.0+ SDK
- SQL Server LocalDB

### Quick Start:

#### Option 1: Full System (Recommended)
```powershell
.\start-full-system.ps1
```

#### Option 2: Manual Setup
```powershell
# Terminal 1: Start AI API
.\start-ai-api.ps1

# Terminal 2: Start Web App
.\start-webapp.ps1
```

#### Option 3: Individual Services
```powershell
# AI API only
cd AI_API
python start_api.py

# Web App only
dotnet run
```

### Python Dependencies:
```
fastapi==0.104.1          # Web framework
uvicorn==0.24.0           # ASGI server
python-multipart==0.0.6   # File upload support
pillow==10.1.0            # Image processing
torch==2.1.1              # Deep learning framework
torchvision==0.16.1       # Computer vision utilities
transformers==4.35.2      # Pre-trained models
numpy==1.24.3             # Numerical computing
opencv-python==4.8.1.78   # Computer vision
```

## API Endpoints

### Health & Status
- **GET** `/` - Root endpoint with basic info
- **GET** `/health` - Detailed health status
- **GET** `/model-info` - AI model information

### Prediction
- **POST** `/predict` - Single image prediction
- **POST** `/predict-batch` - Multiple image prediction

### Information
- **GET** `/breeds` - Supported breed list with categories
- **GET** `/docs` - Interactive API documentation

## Error Handling

### Client-Side Errors:
- File validation failures
- Network connectivity issues
- Request timeout handling
- Invalid file format errors

### Server-Side Errors:
- AI service unavailability
- Model loading failures
- Image processing errors
- Database connection issues

### Fallback Mechanisms:
1. **Health Check Failure** → Automatic mock service usage
2. **API Timeout** → Graceful degradation with user notification
3. **Model Not Loaded** → Service unavailable message
4. **Network Error** → Offline mode with cached predictions

## Testing

### API Testing:
```python
# Run comprehensive API tests
cd AI_API
python test_api.py
```

### Web Application Testing:
1. Start both services
2. Navigate to `https://localhost:5001`
3. Login with admin credentials
4. Check Admin → AI API Status
5. Upload test images
6. Verify predictions work

### Health Check Testing:
- Visit: `http://localhost:8000/health`
- Admin Dashboard: AI API Status page
- Manual connection test button

## Monitoring & Logging

### Application Logs:
- AI API health check results
- Prediction service selection (real vs mock)
- Error details with stack traces
- Performance metrics (response times)

### Admin Dashboard Metrics:
- API response time monitoring
- Model loading status
- Service availability percentage
- Prediction accuracy statistics

## Production Deployment

### Docker Support:
```dockerfile
# AI API containerization
cd AI_API
docker build -t nandivision-ai-api .
docker run -p 8000:8000 nandivision-ai-api
```

### Environment Variables:
```bash
# AI API Configuration
API_HOST=0.0.0.0
API_PORT=8000
MODEL_PATH=./models/breed_classifier.pth
LOG_LEVEL=INFO

# Web App Configuration
ASPNETCORE_ENVIRONMENT=Production
ConnectionStrings__DefaultConnection="..."
AIApiSettings__BaseUrl="http://ai-api:8000"
```

### Load Balancing:
- Multiple AI API instances behind load balancer
- Health check endpoint for load balancer monitoring
- Graceful shutdown handling for zero-downtime deployments

## Security Considerations

### API Security:
- CORS configuration for web app origins
- File upload validation and size limits
- Request rate limiting (production)
- Input sanitization for all endpoints

### Authentication:
- Web app handles user authentication
- AI API is internal service (no auth required)
- Admin-only access to API status monitoring

## Performance Optimization

### Caching:
- API health status caching (1-minute TTL)
- Model loading optimization
- Image preprocessing caching

### Async Operations:
- All HTTP requests use async/await
- Non-blocking file operations
- Concurrent request handling

### Resource Management:
- Proper disposal of HTTP clients
- Memory-efficient image processing
- Connection pooling for database operations

## Future Enhancements

### AI Model Improvements:
- Real trained model integration
- Model versioning and A/B testing
- Confidence threshold tuning
- Additional breed support

### API Features:
- Batch processing optimization
- Image quality assessment
- Prediction explanation/visualization
- Model performance metrics

### Monitoring:
- Application Performance Monitoring (APM)
- Custom metrics and dashboards
- Alert system for service failures
- Usage analytics and reporting