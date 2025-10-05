# Soil Analysis Pro

A comprehensive full-stack web application for AI-powered soil analysis, featuring React frontend and Python FastAPI backend with machine learning capabilities.

## 🌱 Features

- **AI-Powered Analysis**: Advanced machine learning algorithms for soil health prediction
- **Dual Analysis Modes**: Both sensor data analysis and image-based soil analysis
- **Real-time Monitoring**: Live soil condition monitoring with instant insights
- **User Authentication**: Secure JWT-based authentication system
- **Responsive Design**: Modern, mobile-friendly user interface
- **Dashboard Analytics**: Comprehensive analytics and historical data tracking
- **RESTful API**: Clean, well-documented API endpoints

## 🏗️ Architecture

### Backend (Python/FastAPI)
- **Framework**: FastAPI with async support
- **Database**: MongoDB with Motor async driver
- **ML Framework**: scikit-learn for soil analysis models
- **Authentication**: JWT tokens with bcrypt password hashing
- **File Upload**: Image processing with PIL
- **Data Processing**: Pandas and NumPy for data manipulation

### Frontend (React)
- **Framework**: React 18 with functional components and hooks
- **Styling**: Tailwind CSS with custom components
- **Animations**: Framer Motion for smooth interactions
- **Routing**: React Router DOM for navigation
- **State Management**: React Context API for global state
- **HTTP Client**: Axios with interceptors for API communication

## 📋 Prerequisites

Before running this application, ensure you have:

- **Node.js** (version 16.0 or higher)
- **Python** (version 3.8 or higher)
- **MongoDB** (local installation or MongoDB Atlas)
- **npm** or **yarn** package manager

## 🚀 Quick Start

### 1. Clone and Setup

```bash
# Navigate to the website directory
cd website

# Setup backend
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Setup frontend
cd ../frontend
npm install
```

### 2. Configuration

#### Backend Environment (.env)
Create a `.env` file in the `backend` directory:

```env
# Database Configuration
MONGO_URL=mongodb://localhost:27017
DB_NAME=soil_analysis

# JWT Configuration
JWT_SECRET=your-super-secret-key-change-in-production-12345

# CORS Configuration
CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000

# Application Configuration
DEBUG=true
LOG_LEVEL=INFO
```

#### Frontend Environment (.env)
Create a `.env` file in the `frontend` directory:

```env
REACT_APP_API_URL=http://localhost:8000
GENERATE_SOURCEMAP=false
SKIP_PREFLIGHT_CHECK=true
```

### 3. Database Setup

#### Option A: Local MongoDB
1. Install MongoDB locally
2. Start MongoDB service
3. The application will create the database automatically

#### Option B: MongoDB Atlas
1. Create a MongoDB Atlas account
2. Create a new cluster
3. Get connection string and update `MONGO_URL` in backend `.env`

### 4. Running the Application

#### Start Backend Server
```bash 
how to run all code 
# Step 1: Backend directory mein navigate kariye
cd "D:\Dash1\website\backend"

# Step 2: Virtual environment activate kariye
.\venv\Scripts\Activate.ps1

# Step 3: Server start kariye
python -m uvicorn server:app --reload --host 127.0.0.1 --port 8001d
```

#### Start Frontend Development Server
```bash
cd frontend
npm start
```

The application will be available at:
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000 or http://127.0.0.1:8001/
- **API Documentation**: http://localhost:8000/docs

## 📖 Usage

### 1. User Registration
1. Visit the landing page
2. Click "Get Started" or "Sign Up"
3. Fill in your details and create an account

### 2. Sensor Analysis
1. Navigate to the Analysis page
2. Select "Sensor Analysis" tab
3. Input soil sensor data:
   - Soil moisture (%)
   - Temperature readings
   - pH levels
   - Nutrient levels (NPK)
   - Light intensity
4. Optionally add location data
5. Click "Analyze Sensor Data"

### 3. Image Analysis
1. Navigate to the Analysis page
2. Select "Image Analysis" tab
3. Upload a soil image
4. Optionally add location data
5. Click "Analyze Image"

### 4. Dashboard
- View analysis statistics
- Track analysis history
- Monitor trends over time

## 🧠 Machine Learning Model

The application uses a Random Forest classifier trained on soil health data with the following features:

- **Input Features**: 11 soil and environmental parameters
- **Output**: Plant health status (Healthy, Moderate Stress, High Stress)
- **Model Performance**: Automatically evaluated and retrained as needed
- **Data Processing**: StandardScaler for feature normalization

### Model Features:
1. Soil_Moisture
2. Ambient_Temperature  
3. Soil_Temperature
4. Humidity
5. Light_Intensity
6. Soil_pH
7. Nitrogen_Level
8. Phosphorus_Level
9. Potassium_Level
10. Chlorophyll_Content
11. Electrochemical_Signal

## 🔧 API Endpoints

### Authentication
- `POST /api/auth/signup` - User registration
- `POST /api/auth/login` - User login

### Analysis
- `POST /api/analyze/sensor` - Analyze sensor data
- `POST /api/analyze/image` - Analyze soil image
- `GET /api/analyses` - Get user's analysis history

### User Management
- `GET /api/profile` - Get user profile
- `PUT /api/profile` - Update user profile
- `GET /api/dashboard/stats` - Get dashboard statistics

## 🎨 UI Components

### Pages
- **Landing**: Marketing page with features and call-to-action
- **Login/Signup**: Authentication forms with validation
- **Dashboard**: Analytics overview and recent activity
- **Analysis**: Dual-mode analysis interface (sensor/image)
- **Profile**: User account management

### Components
- **Navbar**: Responsive navigation with mobile support
- **AuthContext**: Global authentication state management
- **Motion Components**: Smooth animations and transitions

## 🔒 Security Features

- JWT token authentication
- Password hashing with bcrypt
- CORS protection
- Input validation and sanitization
- Secure file upload handling
- SQL injection prevention (NoSQL)

## 🌍 Environment Variables

### Backend
- `MONGO_URL`: MongoDB connection string
- `DB_NAME`: Database name
- `JWT_SECRET`: JWT signing secret
- `CORS_ORIGINS`: Allowed origins for CORS
- `DEBUG`: Debug mode flag
- `LOG_LEVEL`: Logging level

### Frontend
- `REACT_APP_API_URL`: Backend API URL

## 📱 Responsive Design

The application is fully responsive and optimized for:
- **Desktop**: Full-featured interface
- **Tablet**: Adapted layout with touch-friendly controls
- **Mobile**: Simplified navigation and optimized forms

## 🧪 Testing

### Backend Testing
```bash
cd backend
pytest tests/
```

### Frontend Testing
```bash
cd frontend
npm test
```

## 🚀 Deployment

### Backend Deployment
1. Set production environment variables
2. Use production WSGI server (gunicorn)
3. Configure reverse proxy (nginx)
4. Set up SSL certificates

### Frontend Deployment
```bash
cd frontend
npm run build
# Deploy build/ directory to static hosting
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support, please:
1. Check the documentation
2. Search existing issues
3. Create a new issue with detailed information

## 🔮 Future Enhancements

- [ ] Real-time sensor data integration
- [ ] Weather API integration
- [ ] Advanced ML models (deep learning)
- [ ] Multi-language support
- [ ] Mobile app development
- [ ] Satellite imagery analysis
- [ ] IoT device integration
- [ ] Advanced analytics and reporting

---

**Soil Analysis Pro** - Revolutionizing agriculture with AI-powered soil analysis.









add weather forcasting system and location so that analysis of crop get more accurate and enhanced. and also recomendation system the required fertilizer. 
I'll enhance your Soil Analysis Pro with weather forecasting and location-based analysis for more accurate crop recommendations and fertilizer suggestions.
Install weather and location dependencies
Create weather service module
Add location service with reverse geocoding
Enhance ML model with weather data
Create crop recommendation system
Add fertilizer recommendation engine
Update API endpoints with weather integration
Create weather dashboard component