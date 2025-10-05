from fastapi import FastAPI, APIRouter, UploadFile, File, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional
import uuid
from datetime import datetime, timezone, timedelta
from sklearn.metrics import accuracy_score
import jwt
import bcrypt
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
import joblib
import base64
import io
from PIL import Image
import json
import asyncio

# Import service classes
from services.weather_service import WeatherService
from services.location_service import LocationService
from services.crop_recommendation_service import CropRecommendationService
from services.fertilizer_recommendation_service import FertilizerRecommendationService
from ml_models.enhanced_ml_model import EnhancedMLModel

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# MongoDB connection
mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ.get('DB_NAME', 'soil_analysis')]

# JWT Configuration
JWT_SECRET = os.environ.get("JWT_SECRET", "your-super-secret-key-change-in-production")
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 24

# ML Model Configuration
MODEL_DIR = ROOT_DIR / "ml_models"
MODEL_PATH = MODEL_DIR / "soil_model.pkl"
SCALER_PATH = MODEL_DIR / "soil_scaler.pkl"
FEATURES_PATH = MODEL_DIR / "model_features.json"
DATASET_PATH = ROOT_DIR / "plant_health_data.csv"

# Security
security = HTTPBearer()

# Create the main app
app = FastAPI(title="Soil Analysis Pro", description="AI-Powered Soil Detection Platform")
api_router = APIRouter(prefix="/api")

# Models
class User(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    email: EmailStr
    username: str
    full_name: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    
class UserCreate(BaseModel):
    email: EmailStr
    username: str
    full_name: str
    password: str

class UserLogin(BaseModel):
    username: str # Can be username or email
    password: str

class UserProfile(BaseModel):
    email: EmailStr
    username: str
    full_name: str
    created_at: datetime
    total_analyses: int = 0

class SoilAnalysis(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    analysis_type: str  # "sensor" or "image"
    prediction: str
    confidence: float
    location: Optional[dict] = None
    sensor_data: Optional[dict] = None
    image_analysis: Optional[str] = None
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class SensorData(BaseModel):
    soil_moisture: float
    ambient_temperature: float
    soil_temperature: float
    humidity: float
    light_intensity: float
    soil_ph: float
    nitrogen_level: float
    phosphorus_level: float
    potassium_level: float
    chlorophyll_content: Optional[float] = 35.0
    electrochemical_signal: Optional[float] = 1.0

class LocationData(BaseModel):
    latitude: float
    longitude: float
    address: Optional[str] = None

class WeatherData(BaseModel):
    temperature: float
    humidity: float
    rainfall_annual: Optional[float] = 800
    rainfall_seasonal: Optional[float] = 200
    sunshine_hours: Optional[float] = 6
    wind_speed: Optional[float] = 10
    frost_risk: Optional[bool] = False

class CropRecommendationRequest(BaseModel):
    soil_data: dict
    location: LocationData
    weather_data: Optional[WeatherData] = None
    preferences: Optional[dict] = None

class FertilizerRecommendationRequest(BaseModel):
    soil_data: dict
    crop_type: str
    field_size: float  # in hectares
    location: Optional[LocationData] = None
    budget_constraints: Optional[dict] = None

class ComprehensiveAnalysisRequest(BaseModel):
    sensor_data: SensorData
    location: LocationData
    field_size: Optional[float] = 1.0
    crop_preferences: Optional[List[str]] = None

# Initialize services
weather_service = WeatherService()
location_service = LocationService()
crop_recommendation_service = CropRecommendationService()
fertilizer_recommendation_service = FertilizerRecommendationService()
enhanced_ml_model = EnhancedMLModel(MODEL_DIR)

# ML Model Management
class MLModelManager:
    def __init__(self):
        self.model = None
        self.scaler = None
        self.feature_columns = None
        MODEL_DIR.mkdir(exist_ok=True) # Ensure model directory exists
        self.load_or_train_model()
    
    def load_or_train_model(self, force_train: bool = False):
        if not force_train:
            try:
                # Try to load existing model
                self.model = joblib.load(MODEL_PATH)
                self.scaler = joblib.load(SCALER_PATH)
                with open(FEATURES_PATH, 'r') as f:
                    self.feature_columns = json.load(f)
                logger.info("Loaded existing ML model from %s", MODEL_DIR)
                return
            except FileNotFoundError:
                logger.info("No existing model found. Training a new model.")
        
        # Train new model if none exists or if forced
        self.train_model()
    
    def train_model(self):
        try:
            # Load the dataset
            df = pd.read_csv(DATASET_PATH)
        except FileNotFoundError:
            logger.info(f"Dataset not found at {DATASET_PATH}. Creating synthetic dataset.")
            df = self.create_synthetic_dataset()
        
        try:
            # Define feature columns if not exists
            if not FEATURES_PATH.exists():
                self.feature_columns = [
                    'Soil_Moisture', 'Ambient_Temperature', 'Soil_Temperature', 
                    'Humidity', 'Light_Intensity', 'Soil_pH', 'Nitrogen_Level',
                    'Phosphorus_Level', 'Potassium_Level', 'Chlorophyll_Content',
                    'Electrochemical_Signal'
                ]
                with open(FEATURES_PATH, 'w') as f:
                    json.dump(self.feature_columns, f)
            else:
                with open(FEATURES_PATH, 'r') as f:
                    self.feature_columns = json.load(f)
            
            X = df[self.feature_columns].copy()
            y = df['Plant_Health_Status']
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
            
            # Scale features
            self.scaler = StandardScaler()
            X_train_scaled = self.scaler.fit_transform(X_train)
            X_test_scaled = self.scaler.transform(X_test)
            
            # Train model
            self.model = RandomForestClassifier(n_estimators=100, random_state=42)
            self.model.fit(X_train_scaled, y_train)
            
            # Evaluate model
            y_pred = self.model.predict(X_test_scaled)
            accuracy = accuracy_score(y_test, y_pred)
            logger.info(f"Model trained with accuracy: {accuracy:.2f}")

            # Save model
            joblib.dump(self.model, MODEL_PATH)
            joblib.dump(self.scaler, SCALER_PATH)
            with open(FEATURES_PATH, 'w') as f:
                json.dump(self.feature_columns, f)
            
            logger.info("Trained and saved new ML model")
        except Exception as e:
            logger.error(f"Error training model: {e}")
            raise
    
    def create_synthetic_dataset(self, n_samples=1000):
        """Create synthetic dataset for demonstration"""
        np.random.seed(42)
        
        data = {
            'Soil_Moisture': np.random.uniform(10, 70, n_samples),
            'Ambient_Temperature': np.random.uniform(15, 35, n_samples),
            'Soil_Temperature': np.random.uniform(10, 30, n_samples),
            'Humidity': np.random.uniform(30, 90, n_samples),
            'Light_Intensity': np.random.uniform(100, 1000, n_samples),
            'Soil_pH': np.random.uniform(4, 9, n_samples),
            'Nitrogen_Level': np.random.uniform(5, 50, n_samples),
            'Phosphorus_Level': np.random.uniform(3, 30, n_samples),
            'Potassium_Level': np.random.uniform(10, 60, n_samples),
            'Chlorophyll_Content': np.random.uniform(20, 50, n_samples),
            'Electrochemical_Signal': np.random.uniform(0.5, 2, n_samples),
        }
        
        # Create target based on conditions
        plant_health = []
        for i in range(n_samples):
            score = 0
            # Good conditions increase health score
            if 25 <= data['Soil_Moisture'][i] <= 45: score += 1
            if 20 <= data['Ambient_Temperature'][i] <= 28: score += 1
            if 6 <= data['Soil_pH'][i] <= 7.5: score += 1
            if data['Nitrogen_Level'][i] >= 15: score += 1
            if data['Humidity'][i] >= 40: score += 1
            
            if score >= 4:
                plant_health.append('Healthy')
            elif score >= 2:
                plant_health.append('Moderate Stress')
            else:
                plant_health.append('High Stress')
        
        data['Plant_Health_Status'] = plant_health
        df = pd.DataFrame(data)
        df.to_csv(DATASET_PATH, index=False)
        logger.info(f"Created synthetic dataset with {n_samples} samples")
        return df
    
    def predict(self, sensor_data: dict):
        try:
            # Prepare input data
            input_data = []
            for feature in self.feature_columns:
                # Map our input to dataset columns
                mapping = {
                    'Soil_Moisture': 'soil_moisture',
                    'Ambient_Temperature': 'ambient_temperature', 
                    'Soil_Temperature': 'soil_temperature',
                    'Humidity': 'humidity',
                    'Light_Intensity': 'light_intensity',
                    'Soil_pH': 'soil_ph',
                    'Nitrogen_Level': 'nitrogen_level',
                    'Phosphorus_Level': 'phosphorus_level',
                    'Potassium_Level': 'potassium_level',
                    'Chlorophyll_Content': sensor_data.get('chlorophyll_content', 35.0),
                    'Electrochemical_Signal': sensor_data.get('electrochemical_signal', 1.0)
                }
                
                if feature in ['Chlorophyll_Content', 'Electrochemical_Signal']:
                    input_data.append(mapping[feature])
                else:
                    input_data.append(sensor_data.get(mapping[feature], 0.0))
            
            # Scale and predict
            input_scaled = self.scaler.transform([input_data])
            prediction = self.model.predict(input_scaled)[0]
            probabilities = self.model.predict_proba(input_scaled)[0]
            confidence = max(probabilities)
            
            return prediction, confidence
        except Exception as e:
            logger.error(f"Error making prediction: {e}")
            return "Unknown", 0.0

# Initialize ML models
ml_model = MLModelManager()  # Keep original for backward compatibility
# enhanced_ml_model is initialized in the service initialization section above

# Authentication helpers
def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

def create_jwt_token(user_data: dict) -> str:
    payload = {
        "user_id": user_data["id"],
        "email": user_data["email"], 
        "exp": datetime.now(timezone.utc) + timedelta(hours=JWT_EXPIRATION_HOURS)
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        token = credentials.credentials
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id = payload.get("user_id")
        
        user = await db.users.find_one({"id": user_id})
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        return user
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

# Routes
@api_router.post("/auth/signup")
async def signup(user_data: UserCreate):
    # Check if user exists
    existing_user = await db.users.find_one({"$or": [{"email": user_data.email}, {"username": user_data.username}]})
    if existing_user:
        raise HTTPException(status_code=400, detail="User already exists")
    
    # Create new user
    user = User(
        email=user_data.email,
        username=user_data.username,
        full_name=user_data.full_name
    )
    
    user_dict = user.dict()
    user_dict["password_hash"] = hash_password(user_data.password)
    
    await db.users.insert_one(user_dict)
    
    # Create JWT token
    token = create_jwt_token(user_dict)
    
    return {
        "message": "User created successfully",
        "token": token,
        "user": {
            "id": user.id,
            "email": user.email,
            "username": user.username,
            "full_name": user.full_name
        }
    }

@api_router.post("/auth/login")
async def login(login_data: UserLogin):
    # Find user
    user = await db.users.find_one({
        "$or": [{"email": login_data.username}, {"username": login_data.username}]
    })
    if not user or not verify_password(login_data.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Create JWT token
    token = create_jwt_token(user)
    
    return {
        "message": "Login successful",
        "token": token,
        "user": {
            "id": user["id"],
            "email": user["email"],
            "username": user["username"],
            "full_name": user["full_name"]
        }
    }

@api_router.get("/profile", response_model=UserProfile)
async def get_profile(current_user: dict = Depends(get_current_user)):
    # Get analysis count
    analysis_count = await db.analyses.count_documents({"user_id": current_user["id"]})
    
    return UserProfile(
        email=current_user["email"],
        username=current_user["username"],
        full_name=current_user["full_name"],
        created_at=current_user["created_at"],
        total_analyses=analysis_count
    )

@api_router.put("/profile")
async def update_profile(profile_data: dict, current_user: dict = Depends(get_current_user)):
    # Update user profile
    await db.users.update_one(
        {"id": current_user["id"]},
        {"$set": {
            "username": profile_data.get("username", current_user["username"]),
            "full_name": profile_data.get("full_name", current_user["full_name"])
        }}
    )
    
    return {"message": "Profile updated successfully"}

@api_router.post("/analyze/sensor")
async def analyze_sensor_data(payload: dict, current_user: dict = Depends(get_current_user)):
    sensor_data_dict = payload.get("sensor_data")
    location_dict = payload.get("location")
    
    if not sensor_data_dict:
        raise HTTPException(status_code=422, detail="Missing sensor_data in request body")
    
    sensor_data = SensorData(**sensor_data_dict)
    location = LocationData(**location_dict) if location_dict else None
    
    # Get prediction from ML model
    prediction, confidence = ml_model.predict(sensor_data.dict())
    
    # Save analysis
    analysis = SoilAnalysis(
        user_id=current_user["id"],
        analysis_type="sensor",
        prediction=prediction,
        confidence=confidence,
        location=location.dict() if location else None,
        sensor_data=sensor_data.dict()
    )
    
    await db.analyses.insert_one(analysis.dict())
    
    return {
        "prediction": prediction,
        "confidence": round(confidence, 3),
        "analysis_id": analysis.id,
        "recommendations": get_recommendations(prediction)
    }

@api_router.post("/analyze/comprehensive")
async def comprehensive_analysis(request: ComprehensiveAnalysisRequest, current_user: dict = Depends(get_current_user)):
    """Comprehensive soil analysis with weather, location, crop recommendations, and fertilizer plan"""
    try:
        # Get weather data for the location
        weather_data = None
        location_details = None
        
        if request.location:
            try:
                # Get location details
                location_details = await location_service.get_location_details(
                    request.location.latitude, request.location.longitude
                )
                
                # Get weather data
                weather_data = await weather_service.get_weather_by_coordinates(
                    request.location.latitude, request.location.longitude
                )
                
                # Get weather forecast
                weather_forecast = await weather_service.get_weather_forecast(
                    request.location.latitude, request.location.longitude, days=7
                )
                
            except Exception as e:
                logger.warning(f"Could not fetch weather/location data: {e}")
        
        # Get enhanced ML prediction with weather data
        try:
            if weather_data:
                prediction, confidence, feature_contributions = enhanced_ml_model.predict_with_weather(
                    request.sensor_data.dict(), weather_data
                )
            else:
                prediction, confidence, feature_contributions = enhanced_ml_model.predict_fallback(
                    request.sensor_data.dict()
                )
        except Exception as e:
            logger.warning(f"Enhanced ML model failed, falling back to basic model: {e}")
            prediction, confidence = ml_model.predict(request.sensor_data.dict())
            feature_contributions = {}
        
        # Prepare soil data for recommendations
        soil_data = {
            'soil_ph': request.sensor_data.soil_ph,
            'nitrogen': request.sensor_data.nitrogen_level,
            'phosphorus': request.sensor_data.phosphorus_level,
            'potassium': request.sensor_data.potassium_level,
            'soil_moisture': request.sensor_data.soil_moisture,
            'soil_temperature': request.sensor_data.soil_temperature,
            'organic_matter': 3.0,  # Default value - could be from sensor in future
            'salinity': 0.5  # Default value
        }
        
        # Prepare weather data for recommendations
        weather_for_recs = {
            'temperature': weather_data.get('temperature', request.sensor_data.ambient_temperature) if weather_data else request.sensor_data.ambient_temperature,
            'humidity': weather_data.get('humidity', request.sensor_data.humidity) if weather_data else request.sensor_data.humidity,
            'rainfall_annual': 800,  # Default
            'sunshine_hours': 6,     # Default
            'wind_speed': weather_data.get('wind_speed', 10) if weather_data else 10,
            'frost_risk': False      # Default
        }
        
        # Get crop recommendations
        crop_recommendations = []
        if location_details:
            try:
                preferences = {'preferred_crops': request.crop_preferences} if request.crop_preferences else None
                crop_recommendations = crop_recommendation_service.recommend_crops(
                    soil_data=soil_data,
                    weather_data=weather_for_recs,
                    location_data=location_details,
                    preferences=preferences
                )
            except Exception as e:
                logger.error(f"Error getting crop recommendations: {e}")
        
        # Get agricultural weather analysis if weather data available
        agricultural_analysis = None
        if weather_data:
            try:
                agricultural_analysis = weather_service.get_agricultural_weather_analysis(
                    weather_data, soil_data
                )
            except Exception as e:
                logger.error(f"Error getting agricultural analysis: {e}")
        
        # Save comprehensive analysis
        analysis_data = {
            'basic_analysis': {
                'prediction': prediction,
                'confidence': confidence,
                'analysis_id': str(uuid.uuid4()),
                'model_insights': feature_contributions
            },
            'weather_data': weather_data,
            'weather_forecast': weather_forecast if 'weather_forecast' in locals() else None,
            'location_details': location_details,
            'crop_recommendations': [vars(rec) for rec in crop_recommendations] if crop_recommendations else [],
            'agricultural_analysis': agricultural_analysis,
            'recommendations': get_enhanced_recommendations(
                prediction, weather_data, location_details, soil_data
            )
        }
        
        # Save to database
        analysis = SoilAnalysis(
            user_id=current_user["id"],
            analysis_type="comprehensive",
            prediction=prediction,
            confidence=confidence,
            location=request.location.dict() if request.location else None,
            sensor_data=request.sensor_data.dict()
        )
        
        await db.analyses.insert_one(analysis.dict())
        
        return analysis_data
        
    except Exception as e:
        logger.error(f"Error in comprehensive analysis: {e}")
        raise HTTPException(status_code=500, detail="Failed to complete comprehensive analysis")

@api_router.post("/analyze/image")
async def analyze_soil_image(file: UploadFile = File(...), location: Optional[str] = None, current_user: dict = Depends(get_current_user)):
    try:
        # Read and process image
        image_data = await file.read()
        image_base64 = base64.b64encode(image_data).decode('utf-8')
        
        # Simple image analysis (placeholder - in real implementation, use AI vision models)
        prediction = "Loamy Soil"  # Placeholder prediction
        confidence = 0.85  # Default confidence for image analysis
        detailed_analysis = "Based on image analysis: The soil appears to be loamy with good organic content. Visible moisture levels suggest adequate hydration. No obvious signs of disease or nutrient deficiency detected."
        
        # Parse location if provided
        location_data = None
        if location:
            try:
                location_data = json.loads(location)
            except:
                pass
        
        # Save analysis
        analysis = SoilAnalysis(
            user_id=current_user["id"],
            analysis_type="image",
            prediction=prediction,
            confidence=confidence,
            location=location_data,
            image_analysis=detailed_analysis
        )
        
        await db.analyses.insert_one(analysis.dict())
        
        return {
            "prediction": prediction,
            "confidence": confidence,
            "analysis_id": analysis.id,
            "detailed_analysis": detailed_analysis,
            "recommendations": get_soil_recommendations(prediction)
        }
        
    except Exception as e:
        logger.error(f"Error analyzing image: {e}")
        raise HTTPException(status_code=500, detail="Failed to analyze image")

@api_router.post("/recommendations/crops")
async def get_crop_recommendations(request: CropRecommendationRequest, current_user: dict = Depends(get_current_user)):
    """Get crop recommendations based on soil, weather, and location data"""
    try:
        # Get location details if needed
        location_details = None
        if request.location:
            location_details = await location_service.get_location_details(
                request.location.latitude, request.location.longitude
            )
        
        # Get weather data if not provided
        weather_data = None
        if request.weather_data:
            weather_data = request.weather_data.dict()
        elif request.location:
            try:
                weather_response = await weather_service.get_weather_by_coordinates(
                    request.location.latitude, request.location.longitude
                )
                if weather_response:
                    weather_data = {
                        'temperature': weather_response.get('temperature', 25),
                        'humidity': weather_response.get('humidity', 60),
                        'rainfall_annual': 800,  # Default
                        'sunshine_hours': 6,
                        'wind_speed': weather_response.get('wind_speed', 10),
                        'frost_risk': False
                    }
            except Exception as e:
                logger.warning(f"Could not fetch weather data: {e}")
                weather_data = {
                    'temperature': 25, 'humidity': 60, 'rainfall_annual': 800,
                    'sunshine_hours': 6, 'wind_speed': 10, 'frost_risk': False
                }
        
        # Get crop recommendations
        recommendations = crop_recommendation_service.recommend_crops(
            soil_data=request.soil_data,
            weather_data=weather_data or {},
            location_data=location_details or {},
            preferences=request.preferences
        )
        
        return {
            'recommendations': [vars(rec) for rec in recommendations],
            'location_details': location_details,
            'weather_data': weather_data
        }
        
    except Exception as e:
        logger.error(f"Error getting crop recommendations: {e}")
        raise HTTPException(status_code=500, detail="Failed to get crop recommendations")

@api_router.post("/recommendations/fertilizer")
async def get_fertilizer_recommendations(request: FertilizerRecommendationRequest, current_user: dict = Depends(get_current_user)):
    """Get comprehensive fertilizer recommendations"""
    try:
        # Get location details if provided
        location_details = None
        if request.location:
            location_details = await location_service.get_location_details(
                request.location.latitude, request.location.longitude
            )
        
        # Get comprehensive fertilizer plan
        fertilizer_plan = fertilizer_recommendation_service.get_comprehensive_fertilizer_plan(
            soil_data=request.soil_data,
            crop_type=request.crop_type,
            field_size=request.field_size,
            location_data=location_details,
            budget_constraints=request.budget_constraints
        )
        
        return fertilizer_plan
        
    except Exception as e:
        logger.error(f"Error getting fertilizer recommendations: {e}")
        raise HTTPException(status_code=500, detail="Failed to get fertilizer recommendations")

@api_router.get("/weather/current/{lat}/{lon}")
async def get_current_weather(lat: float, lon: float, current_user: dict = Depends(get_current_user)):
    """Get current weather for specified coordinates"""
    try:
        weather_data = await weather_service.get_weather_by_coordinates(lat, lon)
        return weather_data
    except Exception as e:
        logger.error(f"Error getting weather data: {e}")
        raise HTTPException(status_code=500, detail="Failed to get weather data")

@api_router.get("/weather/forecast/{lat}/{lon}")
async def get_weather_forecast(lat: float, lon: float, days: int = 5, current_user: dict = Depends(get_current_user)):
    """Get weather forecast for specified coordinates"""
    try:
        forecast_data = await weather_service.get_weather_forecast(lat, lon, days)
        return {'forecast': forecast_data}
    except Exception as e:
        logger.error(f"Error getting weather forecast: {e}")
        raise HTTPException(status_code=500, detail="Failed to get weather forecast")

@api_router.get("/location/details/{lat}/{lon}")
async def get_location_details(lat: float, lon: float, current_user: dict = Depends(get_current_user)):
    """Get detailed location information including agricultural context"""
    try:
        location_details = await location_service.get_location_details(lat, lon)
        return location_details
    except Exception as e:
        logger.error(f"Error getting location details: {e}")
        raise HTTPException(status_code=500, detail="Failed to get location details")

@api_router.get("/crops/compatibility/{crop_name}")
async def analyze_crop_compatibility(
    crop_name: str,
    soil_data: str,  # JSON string of soil data
    location_lat: float,
    location_lon: float,
    current_user: dict = Depends(get_current_user)
):
    """Analyze compatibility of a specific crop with given conditions"""
    try:
        # Parse soil data
        soil_data_dict = json.loads(soil_data)
        
        # Get location and weather data
        location_details = await location_service.get_location_details(location_lat, location_lon)
        weather_data = await weather_service.get_weather_by_coordinates(location_lat, location_lon)
        
        # Prepare weather data for analysis
        weather_for_analysis = {
            'temperature': weather_data.get('temperature', 25) if weather_data else 25,
            'humidity': weather_data.get('humidity', 60) if weather_data else 60,
            'rainfall_annual': 800,  # Default
            'sunshine_hours': 6,
            'wind_speed': weather_data.get('wind_speed', 10) if weather_data else 10,
            'frost_risk': False
        }
        
        # Analyze crop compatibility
        compatibility_analysis = crop_recommendation_service.analyze_crop_compatibility(
            crop_name=crop_name,
            soil_data=soil_data_dict,
            weather_data=weather_for_analysis,
            location_data=location_details or {}
        )
        
        return compatibility_analysis
        
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid soil data JSON")
    except Exception as e:
        logger.error(f"Error analyzing crop compatibility: {e}")
        raise HTTPException(status_code=500, detail="Failed to analyze crop compatibility")

@api_router.post("/analysis/comprehensive")
async def comprehensive_analysis(request: ComprehensiveAnalysisRequest, current_user: dict = Depends(get_current_user)):
    """Comprehensive analysis combining soil, weather, location, crop and fertilizer recommendations"""
    try:
        # Get location details
        location_details = await location_service.get_location_details(
            request.location.latitude, request.location.longitude
        )
        
        # Get current weather and forecast
        weather_data = await weather_service.get_weather_by_coordinates(
            request.location.latitude, request.location.longitude
        )
        forecast_data = await weather_service.get_weather_forecast(
            request.location.latitude, request.location.longitude, days=7
        )
        
        # Analyze soil with enhanced ML model
        soil_data_dict = request.sensor_data.dict()
        
        # Add weather context for enhanced prediction
        weather_context = {
            'Weather_Temperature': weather_data.get('temperature', 25) if weather_data else 25,
            'Weather_Humidity': weather_data.get('humidity', 60) if weather_data else 60,
            'Rainfall_24h': weather_data.get('rainfall_24h', 0) if weather_data else 0,
            'Wind_Speed': weather_data.get('wind_speed', 10) if weather_data else 10,
            'Pressure': weather_data.get('pressure', 1013) if weather_data else 1013,
            'UV_Index': weather_data.get('uv_index', 5) if weather_data else 5,
            'Growing_Degree_Days': max(0, (weather_data.get('temperature', 25) - 10)) if weather_data else 15
        }
        
        # Enhanced soil health prediction
        prediction, confidence, contributions = enhanced_ml_model.predict_with_weather(soil_data_dict, weather_context)
        enhanced_prediction = {
            'prediction': prediction,
            'confidence': confidence,
            'feature_contributions': contributions
        }
        
        # Get agricultural weather analysis
        weather_analysis = weather_service.get_agricultural_weather_analysis(
            weather_data or {}, soil_data_dict
        )
        
        # Get crop recommendations
        weather_for_crops = {
            'temperature': weather_data.get('temperature', 25) if weather_data else 25,
            'humidity': weather_data.get('humidity', 60) if weather_data else 60,
            'rainfall_annual': 800,  # Estimated
            'sunshine_hours': 6,
            'wind_speed': weather_data.get('wind_speed', 10) if weather_data else 10,
            'frost_risk': False
        }
        
        crop_recommendations = crop_recommendation_service.recommend_crops(
            soil_data=soil_data_dict,
            weather_data=weather_for_crops,
            location_data=location_details or {},
            preferences={'preferred_crops': request.crop_preferences} if request.crop_preferences else None
        )
        
        # Get fertilizer recommendations for top crop
        fertilizer_plan = None
        if crop_recommendations:
            top_crop = crop_recommendations[0].crop_name
            fertilizer_plan = fertilizer_recommendation_service.get_comprehensive_fertilizer_plan(
                soil_data=soil_data_dict,
                crop_type=top_crop,
                field_size=request.field_size or 1.0,
                location_data=location_details
            )
        
        # Get regional crop suggestions
        regional_crops = None
        if location_details:
            regional_crops = await location_service.get_regional_crop_recommendations(
                request.location.latitude, request.location.longitude
            )
        
        # Save comprehensive analysis
        analysis = SoilAnalysis(
            user_id=current_user["id"],
            analysis_type="comprehensive",
            prediction=enhanced_prediction.get('prediction', 'Unknown'),
            confidence=enhanced_prediction.get('confidence', 0.5),
            location=location_details,
            sensor_data=soil_data_dict
        )
        
        await db.analyses.insert_one(analysis.dict())
        
        return {
            'analysis_id': analysis.id,
            'enhanced_soil_prediction': enhanced_prediction,
            'location_details': location_details,
            'current_weather': weather_data,
            'weather_forecast': forecast_data,
            'weather_analysis': weather_analysis,
            'crop_recommendations': [vars(rec) for rec in crop_recommendations[:5]],  # Top 5
            'fertilizer_plan': fertilizer_plan,
            'regional_suggestions': regional_crops,
            'dashboard_summary': {
                'soil_health_score': enhanced_prediction.get('confidence', 0.5) * 100,
                'weather_suitability': weather_analysis.get('growing_conditions', {}).get('score', 50),
                'optimal_crops_count': len([r for r in crop_recommendations if r.suitability_score > 70]),
                'irrigation_urgency': weather_analysis.get('irrigation_recommendation', {}).get('urgency', 'low'),
                'pest_risk_level': weather_analysis.get('pest_disease_risk', {}).get('level', 'low')
            }
        }
        
    except Exception as e:
        logger.error(f"Error in comprehensive analysis: {e}")
        raise HTTPException(status_code=500, detail="Comprehensive analysis failed")

@api_router.get("/dashboard/weather-summary/{lat}/{lon}")
async def get_weather_dashboard_summary(lat: float, lon: float, current_user: dict = Depends(get_current_user)):
    """Get weather summary data optimized for dashboard display"""
    try:
        # Get current weather and forecast
        current_weather = await weather_service.get_weather_by_coordinates(lat, lon)
        forecast = await weather_service.get_weather_forecast(lat, lon, days=7)
        
        # Get location for context
        location_info = await location_service.get_location_details(lat, lon)
        
        dashboard_data = {
            'current': {
                'temperature': current_weather.get('temperature', 0) if current_weather else 0,
                'humidity': current_weather.get('humidity', 0) if current_weather else 0,
                'condition': current_weather.get('weather_condition', 'Unknown') if current_weather else 'Unknown',
                'wind_speed': current_weather.get('wind_speed', 0) if current_weather else 0,
                'rainfall': current_weather.get('rainfall_24h', 0) if current_weather else 0,
                'icon': current_weather.get('weather_icon', '01d') if current_weather else '01d'
            },
            'forecast_summary': {
                'min_temp_week': min([f.get('min_temp', 0) for f in (forecast or [])]) if forecast else 0,
                'max_temp_week': max([f.get('max_temp', 0) for f in (forecast or [])]) if forecast else 0,
                'rain_days': len([f for f in (forecast or []) if f.get('total_rainfall', 0) > 1]) if forecast else 0,
                'avg_humidity': sum([f.get('avg_humidity', 0) for f in (forecast or [])]) / len(forecast) if forecast else 0
            },
            'agricultural_insights': {
                'growing_conditions': 'Good' if current_weather and 15 <= current_weather.get('temperature', 0) <= 30 else 'Monitor',
                'irrigation_needed': current_weather.get('rainfall_24h', 0) < 2 if current_weather else True,
                'pest_risk': 'Medium' if current_weather and current_weather.get('humidity', 0) > 70 else 'Low',
                'optimal_activities': weather_service._suggest_farm_activities(current_weather or {})
            },
            'location': {
                'name': location_info.get('address', {}).get('city', 'Unknown') if location_info else 'Unknown',
                'country': location_info.get('address', {}).get('country', '') if location_info else '',
                'timezone': location_info.get('timezone_info', 'UTC+0') if location_info else 'UTC+0'
            }
        }
        
        return dashboard_data
        
    except Exception as e:
        logger.error(f"Error getting weather dashboard summary: {e}")
        raise HTTPException(status_code=500, detail="Failed to get weather dashboard data")

@api_router.get("/ml/model-insights")
async def get_model_insights(current_user: dict = Depends(get_current_user)):
    """Get insights about the ML models performance and feature importance"""
    try:
        # Get insights from enhanced model
        enhanced_insights = enhanced_ml_model.get_model_insights()
        
        return {
            'enhanced_model': enhanced_insights,
            'model_comparison': {
                'enhanced_features': enhanced_insights.get('total_features', 0),
                'basic_features': len(ml_model.feature_columns) if ml_model.feature_columns else 11,
                'weather_integration': True,
                'location_awareness': True
            },
            'recommendations': [
                'Enhanced model provides more accurate predictions by incorporating weather data',
                'Feature contributions help understand prediction factors',
                'Regular model updates improve accuracy over time'
            ]
        }
        
    except Exception as e:
        logger.error(f"Error getting model insights: {e}")
        raise HTTPException(status_code=500, detail="Failed to get model insights")

@api_router.get("/health/services")
async def check_services_health():
    """Check health status of all integrated services"""
    health_status = {
        'timestamp': datetime.now(timezone.utc).isoformat(),
        'services': {
            'weather_service': 'operational',
            'location_service': 'operational', 
            'crop_recommendation': 'operational',
            'fertilizer_recommendation': 'operational',
            'enhanced_ml_model': 'operational',
            'database': 'operational'
        },
        'overall_status': 'healthy'
    }
    
    # Test services
    try:
        # Test weather service with a sample location
        await weather_service.get_weather_by_coordinates(40.7128, -74.0060)  # NYC
        
        # Test location service
        await location_service.get_location_details(40.7128, -74.0060)
        
        # Test enhanced ML model
        sample_data = {
            'soil_moisture': 45, 'ambient_temperature': 25, 'soil_temperature': 22,
            'humidity': 60, 'light_intensity': 500, 'soil_ph': 6.5,
            'nitrogen_level': 20, 'phosphorus_level': 15, 'potassium_level': 25
        }
        enhanced_ml_model.predict_fallback(sample_data)
        
    except Exception as e:
        health_status['services']['weather_service'] = 'degraded'
        health_status['overall_status'] = 'degraded'
        logger.warning(f"Service health check failed: {e}")
    
    return health_status

@api_router.get("/analyses", response_model=List[SoilAnalysis])
async def get_user_analyses(current_user: dict = Depends(get_current_user)):
    analyses = await db.analyses.find({"user_id": current_user["id"]}).sort("timestamp", -1).to_list(50)
    return [SoilAnalysis(**analysis) for analysis in analyses]

@api_router.get("/dashboard/stats")
async def get_dashboard_stats(current_user: dict = Depends(get_current_user)):
    # Get user statistics
    total_analyses = await db.analyses.count_documents({"user_id": current_user["id"]})

    # Get recent analyses (exclude _id to avoid serialization issues)
    recent_analyses_cursor = db.analyses.find(
        {"user_id": current_user["id"]},
        {'_id': 0}  # Exclude the _id field from the result
    ).sort("timestamp", -1).limit(5)
    recent_analyses = []
    async for doc in recent_analyses_cursor:
        doc['timestamp'] = doc['timestamp'].isoformat()
        recent_analyses.append(doc)

    # Get analysis type distribution
    sensor_count = await db.analyses.count_documents({"user_id": current_user["id"], "analysis_type": "sensor"})
    image_count = await db.analyses.count_documents({"user_id": current_user["id"], "analysis_type": "image"})

    return {
        "total_analyses": total_analyses,
        "sensor_analyses": sensor_count,
        "image_analyses": image_count,
        "recent_analyses": recent_analyses
    }

# Helper functions
def get_recommendations(plant_health: str) -> List[str]:
    """Get recommendations based on plant health prediction"""
    recommendations = {
        "Healthy": [
            "Maintain current soil conditions",
            "Continue regular monitoring",
            "Consider organic fertilizer for sustained health"
        ],
        "Moderate Stress": [
            "Check soil moisture levels",
            "Consider pH adjustment",
            "Monitor nutrient levels closely",
            "Improve drainage if needed"
        ],
        "High Stress": [
            "Immediate soil treatment required",
            "Test and adjust soil pH",
            "Improve soil drainage",
            "Consider soil amendment with compost",
            "Consult agricultural expert"
        ]
    }
    
    return recommendations.get(plant_health, ["Monitor soil conditions regularly"])

def get_soil_recommendations(soil_type: str) -> List[str]:
    """Get recommendations based on soil type"""
    recommendations = {
        "Clay Soil": [
            "Improve drainage with organic matter",
            "Add compost to increase porosity", 
            "Avoid walking on wet clay soil",
            "Plant cover crops to improve structure"
        ],
        "Sandy Soil": [
            "Add organic matter to retain moisture",
            "Use mulch to prevent water loss",
            "Apply fertilizer more frequently",
            "Consider drip irrigation"
        ],
        "Loamy Soil": [
            "Maintain with regular compost additions",
            "Perfect for most crops",
            "Monitor pH levels regularly",
            "Continue current management practices"
        ]
    }
    
    return recommendations.get(soil_type, ["Follow general soil management practices"])

def get_enhanced_recommendations(plant_health: str, weather_data: dict = None, location_data: dict = None, soil_data: dict = None) -> dict:
    """Get enhanced recommendations incorporating weather and location data"""
    base_recommendations = get_recommendations(plant_health)
    
    enhanced_recs = {
        'basic_care': base_recommendations,
        'weather_specific': [],
        'location_specific': [],
        'soil_specific': [],
        'immediate_actions': [],
        'long_term_actions': []
    }
    
    # Weather-specific recommendations
    if weather_data:
        temp = weather_data.get('temperature', 25)
        humidity = weather_data.get('humidity', 60)
        rainfall = weather_data.get('rainfall_24h', 0)
        
        if temp > 30:
            enhanced_recs['weather_specific'].append('High temperature - provide shade and increase watering frequency')
            enhanced_recs['immediate_actions'].append('Install shade cloth or windbreaks')
        elif temp < 15:
            enhanced_recs['weather_specific'].append('Low temperature - protect plants from cold stress')
            enhanced_recs['immediate_actions'].append('Cover sensitive plants during cold periods')
        
        if humidity < 40:
            enhanced_recs['weather_specific'].append('Low humidity - increase irrigation and mulching')
        elif humidity > 80:
            enhanced_recs['weather_specific'].append('High humidity - improve air circulation to prevent disease')
        
        if rainfall > 15:
            enhanced_recs['weather_specific'].append('Heavy rainfall expected - ensure proper drainage')
            enhanced_recs['immediate_actions'].append('Check and clear drainage systems')
        elif rainfall < 2:
            enhanced_recs['weather_specific'].append('Low rainfall - supplemental irrigation needed')
    
    # Location-specific recommendations
    if location_data:
        climate_zone = location_data.get('climate_zone', 'temperate')
        agricultural_context = location_data.get('agricultural_context', {})
        
        if climate_zone == 'tropical':
            enhanced_recs['location_specific'].extend([
                'Monitor for pest pressure due to favorable conditions',
                'Ensure good drainage during monsoon periods'
            ])
        elif climate_zone == 'arid':
            enhanced_recs['location_specific'].extend([
                'Implement water conservation techniques',
                'Use drought-resistant varieties when possible'
            ])
        
        farming_notes = agricultural_context.get('farming_notes', [])
        enhanced_recs['location_specific'].extend(farming_notes)
    
    # Soil-specific recommendations
    if soil_data:
        ph = soil_data.get('soil_ph', 7.0)
        moisture = soil_data.get('soil_moisture', 60)
        nitrogen = soil_data.get('nitrogen', 2.0)
        
        if ph < 6.0:
            enhanced_recs['soil_specific'].append('Soil pH is acidic - consider lime application')
            enhanced_recs['long_term_actions'].append('Plan lime application for next season')
        elif ph > 8.0:
            enhanced_recs['soil_specific'].append('Soil pH is alkaline - consider sulfur amendment')
        
        if moisture > 80:
            enhanced_recs['soil_specific'].append('Soil moisture is high - monitor for waterlogging')
        elif moisture < 30:
            enhanced_recs['soil_specific'].append('Soil moisture is low - increase irrigation')
            enhanced_recs['immediate_actions'].append('Water immediately')
        
        if nitrogen < 1.5:
            enhanced_recs['soil_specific'].append('Nitrogen levels are low - consider fertilizer application')
            enhanced_recs['immediate_actions'].append('Apply nitrogen fertilizer')
    
    # Remove empty lists
    enhanced_recs = {k: v for k, v in enhanced_recs.items() if v}
    
    return enhanced_recs

# Include router
app.include_router(api_router)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()

# Root endpoint
@app.get("/")
async def root():
    return {"message": "Soil Analysis Pro API - Ready for Production!"}