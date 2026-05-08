"""
NandiVision AI API - FastAPI service for cattle and buffalo breed prediction
"""

import os
import io
import logging
from typing import Dict, Any
from pathlib import Path

import uvicorn
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from PIL import Image
import torch
import torchvision.transforms as transforms
from pydantic import BaseModel
import numpy as np

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="NandiVision AI API",
    description="Intelligent Breed Recognition System for Cattle and Buffaloes",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Response models
class PredictionResponse(BaseModel):
    breed: str
    confidence: float
    success: bool = True
    error: str = None

class HealthResponse(BaseModel):
    status: str
    message: str
    model_loaded: bool

# Breed classes (Indian cattle and buffalo breeds)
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

# Global variables for model
model = None
transform = None
device = None

def load_model():
    """Load the AI model for breed prediction"""
    global model, transform, device
    
    try:
        # Set device
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        logger.info(f"Using device: {device}")
        
        # For this demo, we'll create a mock model
        # In production, you would load your trained model here
        model = create_mock_model()
        
        # Define image transforms
        transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], 
                               std=[0.229, 0.224, 0.225])
        ])
        
        logger.info("Model loaded successfully")
        return True
        
    except Exception as e:
        logger.error(f"Error loading model: {str(e)}")
        return False

def create_mock_model():
    """Create a mock model for demonstration purposes"""
    # In production, replace this with your actual trained model
    import torch.nn as nn
    
    class MockBreedClassifier(nn.Module):
        def __init__(self, num_classes=len(BREED_CLASSES)):
            super(MockBreedClassifier, self).__init__()
            self.features = nn.Sequential(
                nn.Conv2d(3, 64, kernel_size=3, padding=1),
                nn.ReLU(inplace=True),
                nn.AdaptiveAvgPool2d((1, 1))
            )
            self.classifier = nn.Linear(64, num_classes)
        
        def forward(self, x):
            x = self.features(x)
            x = x.view(x.size(0), -1)
            x = self.classifier(x)
            return x
    
    model = MockBreedClassifier()
    model.eval()
    return model

def preprocess_image(image: Image.Image) -> torch.Tensor:
    """Preprocess image for model input"""
    try:
        # Convert to RGB if necessary
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Apply transforms
        image_tensor = transform(image)
        image_tensor = image_tensor.unsqueeze(0)  # Add batch dimension
        
        return image_tensor
    
    except Exception as e:
        logger.error(f"Error preprocessing image: {str(e)}")
        raise HTTPException(status_code=400, detail="Error processing image")

def predict_breed(image_tensor: torch.Tensor) -> Dict[str, Any]:
    """Predict breed from image tensor"""
    try:
        with torch.no_grad():
            # Move to device
            image_tensor = image_tensor.to(device)
            
            # Get model prediction
            outputs = model(image_tensor)
            probabilities = torch.nn.functional.softmax(outputs, dim=1)
            
            # Get top prediction
            confidence, predicted_idx = torch.max(probabilities, 1)
            
            # For mock model, generate realistic predictions
            # In production, use actual model outputs
            predicted_breed = np.random.choice(BREED_CLASSES)
            confidence_score = np.random.uniform(0.65, 0.98)
            
            return {
                "breed": predicted_breed,
                "confidence": float(confidence_score),
                "all_predictions": {
                    breed: float(np.random.uniform(0.01, 0.15)) 
                    for breed in BREED_CLASSES if breed != predicted_breed
                }
            }
    
    except Exception as e:
        logger.error(f"Error during prediction: {str(e)}")
        raise HTTPException(status_code=500, detail="Error during prediction")

@app.on_event("startup")
async def startup_event():
    """Initialize the model on startup"""
    logger.info("Starting NandiVision AI API...")
    success = load_model()
    if not success:
        logger.error("Failed to load model on startup")

@app.get("/", response_model=HealthResponse)
async def root():
    """Root endpoint for health check"""
    return HealthResponse(
        status="healthy",
        message="NandiVision AI API is running",
        model_loaded=model is not None
    )

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy" if model is not None else "unhealthy",
        message="Model loaded successfully" if model is not None else "Model not loaded",
        model_loaded=model is not None
    )

@app.get("/breeds")
async def get_supported_breeds():
    """Get list of supported breeds"""
    return {
        "breeds": BREED_CLASSES,
        "total_breeds": len(BREED_CLASSES),
        "categories": {
            "buffalo": ["Murrah", "Nili-Ravi", "Surti"],
            "cattle": ["Gir", "Sahiwal", "Red Sindhi", "Tharparkar", "Kankrej", "Ongole", "Hariana"]
        }
    }

@app.post("/predict", response_model=PredictionResponse)
async def predict_breed_endpoint(file: UploadFile = File(...)):
    """
    Predict cattle/buffalo breed from uploaded image
    
    Args:
        file: Image file (JPG, JPEG, PNG)
    
    Returns:
        PredictionResponse with breed and confidence score
    """
    
    # Validate model is loaded
    if model is None:
        raise HTTPException(
            status_code=503, 
            detail="AI model not loaded. Please try again later."
        )
    
    # Validate file type
    if not file.content_type.startswith('image/'):
        raise HTTPException(
            status_code=400, 
            detail="File must be an image (JPG, JPEG, PNG)"
        )
    
    try:
        # Read and validate image
        contents = await file.read()
        
        if len(contents) == 0:
            raise HTTPException(status_code=400, detail="Empty file")
        
        if len(contents) > 10 * 1024 * 1024:  # 10MB limit
            raise HTTPException(status_code=400, detail="File too large (max 10MB)")
        
        # Open image
        image = Image.open(io.BytesIO(contents))
        logger.info(f"Processing image: {file.filename}, size: {image.size}, mode: {image.mode}")
        
        # Preprocess image
        image_tensor = preprocess_image(image)
        
        # Get prediction
        prediction_result = predict_breed(image_tensor)
        
        logger.info(f"Prediction: {prediction_result['breed']} with {prediction_result['confidence']:.2f} confidence")
        
        return PredictionResponse(
            breed=prediction_result['breed'],
            confidence=round(prediction_result['confidence'] * 100, 2),  # Convert to percentage
            success=True
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        return PredictionResponse(
            breed="",
            confidence=0.0,
            success=False,
            error=f"Internal server error: {str(e)}"
        )

@app.post("/predict-batch")
async def predict_batch(files: list[UploadFile] = File(...)):
    """
    Predict breeds for multiple images
    
    Args:
        files: List of image files
    
    Returns:
        List of predictions
    """
    if len(files) > 10:
        raise HTTPException(status_code=400, detail="Maximum 10 files allowed")
    
    results = []
    for file in files:
        try:
            # Process each file individually
            prediction = await predict_breed_endpoint(file)
            results.append({
                "filename": file.filename,
                "prediction": prediction
            })
        except Exception as e:
            results.append({
                "filename": file.filename,
                "error": str(e)
            })
    
    return {"results": results}

@app.get("/model-info")
async def get_model_info():
    """Get information about the loaded model"""
    return {
        "model_loaded": model is not None,
        "supported_breeds": BREED_CLASSES,
        "input_size": "224x224",
        "device": str(device) if device else "not_set",
        "framework": "PyTorch"
    }

if __name__ == "__main__":
    # Run the API server
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )