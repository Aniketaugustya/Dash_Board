# Soil Analysis Pro - Backend API

FastAPI-based backend for the Soil Analysis Pro application with machine learning capabilities.

## 🚀 Quick Start

1. **Setup Virtual Environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Environment**
   Create a `.env` file with:
   ```env
   MONGO_URL=mongodb://localhost:27017
   DB_NAME=soil_analysis
   JWT_SECRET=your-secret-key
   CORS_ORIGINS=http://localhost:3000
   ```

4. **Run Server**
   ```bash
   uvicorn server:app --reload
   ```

## 📚 API Documentation

### Authentication Endpoints

#### POST /api/auth/signup
Register a new user account.

**Request Body:**
```json
{
  "email": "user@example.com",
  "username": "username",
  "full_name": "Full Name",
  "password": "password123"
}
```

**Response:**
```json
{
  "message": "User created successfully",
  "token": "jwt-token",
  "user": {
    "id": "user-id",
    "email": "user@example.com",
    "username": "username",
    "full_name": "Full Name"
  }
}
```

#### POST /api/auth/login
Authenticate user and return JWT token.

**Request Body:**
```json
{
  "username": "username_or_email",
  "password": "password123"
}
```

### Analysis Endpoints

#### POST /api/analyze/sensor
Analyze soil health using sensor data.

**Request Body:**
```json
{
  "sensor_data": {
    "soil_moisture": 35.0,
    "ambient_temperature": 25.0,
    "soil_temperature": 20.0,
    "humidity": 60.0,
    "light_intensity": 400.0,
    "soil_ph": 6.5,
    "nitrogen_level": 20.0,
    "phosphorus_level": 15.0,
    "potassium_level": 25.0,
    "chlorophyll_content": 35.0,
    "electrochemical_signal": 1.0
  },
  "location": {
    "latitude": 40.7128,
    "longitude": -74.0060,
    "address": "New York, NY"
  }
}
```

**Response:**
```json
{
  "prediction": "Healthy",
  "confidence": 0.95,
  "analysis_id": "analysis-id",
  "recommendations": [
    "Maintain current soil conditions",
    "Continue regular monitoring"
  ]
}
```

#### POST /api/analyze/image
Analyze soil using uploaded image.

**Request:** Multipart form data
- `file`: Image file
- `location` (optional): JSON string with location data

### User Management Endpoints

#### GET /api/profile
Get current user profile information.

**Headers:** `Authorization: Bearer <token>`

**Response:**
```json
{
  "email": "user@example.com",
  "username": "username",
  "full_name": "Full Name",
  "created_at": "2024-01-01T00:00:00Z",
  "total_analyses": 15
}
```

#### PUT /api/profile
Update user profile information.

#### GET /api/dashboard/stats
Get dashboard statistics for current user.

**Response:**
```json
{
  "total_analyses": 15,
  "sensor_analyses": 10,
  "image_analyses": 5,
  "recent_analyses": [...]
}
```

## 🧠 Machine Learning Model

### Model Architecture
- **Algorithm**: Random Forest Classifier
- **Features**: 11 soil and environmental parameters
- **Target**: Plant health status (Healthy, Moderate Stress, High Stress)
- **Preprocessing**: StandardScaler for feature normalization

### Model Training
The model automatically trains on startup if no existing model is found:

1. **Data Loading**: Loads dataset from CSV or creates synthetic data
2. **Feature Engineering**: Processes 11 input features
3. **Train/Test Split**: 80/20 split for model evaluation
4. **Model Training**: Random Forest with 100 estimators
5. **Model Saving**: Saves trained model, scaler, and feature list

### Model Files
- `ml_models/soil_model.pkl`: Trained Random Forest model
- `ml_models/soil_scaler.pkl`: Feature scaler
- `ml_models/model_features.json`: Feature column names

## 🗄️ Database Schema

### Users Collection
```javascript
{
  "_id": ObjectId,
  "id": "uuid-string",
  "email": "user@example.com",
  "username": "username",
  "full_name": "Full Name",
  "password_hash": "bcrypt-hash",
  "created_at": ISODate
}
```

### Analyses Collection
```javascript
{
  "_id": ObjectId,
  "id": "uuid-string",
  "user_id": "user-uuid",
  "analysis_type": "sensor|image",
  "prediction": "Healthy|Moderate Stress|High Stress",
  "confidence": 0.95,
  "location": {
    "latitude": 40.7128,
    "longitude": -74.0060,
    "address": "Location"
  },
  "sensor_data": { ... },
  "image_analysis": "AI analysis text",
  "timestamp": ISODate
}
```

## 🔒 Security

### Authentication
- JWT tokens with configurable expiration
- Bcrypt password hashing
- Token validation middleware

### Input Validation
- Pydantic models for request validation
- Type checking and data sanitization
- SQL injection prevention

### CORS Protection
- Configurable allowed origins
- Preflight request handling

## 📊 Logging

The application uses Python's logging module with:
- Structured log format with timestamps
- Configurable log levels
- Request/response logging
- Error tracking and debugging

## 🛠️ Development

### Code Structure
```
backend/
├── server.py              # Main FastAPI application
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables
└── ml_models/            # ML model files
    ├── soil_model.pkl
    ├── soil_scaler.pkl
    └── model_features.json
```

### Adding New Endpoints
1. Define Pydantic models for request/response
2. Add route handler function
3. Include in API router
4. Update documentation

### Model Retraining
To retrain the ML model:
1. Delete existing model files
2. Restart the server
3. New model will be trained automatically

## 🧪 Testing

Run tests with pytest:
```bash
pytest tests/ -v
```

## 📈 Performance

### Database Optimization
- Indexed user lookups
- Efficient query patterns
- Connection pooling

### Async Operations
- Non-blocking database operations
- Concurrent request handling
- Async file processing

## 🚀 Deployment

### Production Checklist
- [ ] Set strong JWT secret
- [ ] Configure production database
- [ ] Enable HTTPS
- [ ] Set up monitoring
- [ ] Configure logging
- [ ] Use production ASGI server

### Docker Deployment
```dockerfile
FROM python:3.9
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "server:app", "--host", "0.0.0.0", "--port", "8000"]
```

---

For more information, visit the [main project documentation](../README.md).