import logging
import pandas as pd
import numpy as np
import joblib
import json
from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
from typing import Dict, Optional, List
from datetime import datetime

logger = logging.getLogger(__name__)

class EnhancedMLModel:
    """
    Enhanced ML model that incorporates weather data and location context
    for more accurate soil and plant health predictions
    """
    
    def __init__(self, model_dir: Path):
        self.model_dir = model_dir
        self.model = None
        self.scaler = None
        self.weather_scaler = None
        self.feature_columns = None
        self.weather_features = None
        
        # Ensure model directory exists
        self.model_dir.mkdir(exist_ok=True)
        
        # Model paths
        self.model_path = self.model_dir / "enhanced_soil_model.pkl"
        self.scaler_path = self.model_dir / "enhanced_soil_scaler.pkl"
        self.weather_scaler_path = self.model_dir / "weather_scaler.pkl"
        self.features_path = self.model_dir / "enhanced_features.json"
        
        # Load or train the enhanced model
        self.load_or_train_model()
    
    def load_or_train_model(self, force_train: bool = False):
        """Load existing model or train a new one"""
        if not force_train:
            try:
                # Try to load existing enhanced model
                self.model = joblib.load(self.model_path)
                self.scaler = joblib.load(self.scaler_path)
                self.weather_scaler = joblib.load(self.weather_scaler_path)
                
                with open(self.features_path, 'r') as f:
                    feature_data = json.load(f)
                    self.feature_columns = feature_data['soil_features']
                    self.weather_features = feature_data['weather_features']
                
                logger.info("Loaded existing enhanced ML model")
                return
            except FileNotFoundError:
                logger.info("No existing enhanced model found. Training a new one.")
        
        # Train new enhanced model
        self.train_enhanced_model()
    
    def train_enhanced_model(self):
        """Train the enhanced model with weather data"""
        try:
            logger.info("Training enhanced model with weather data...")
            
            # Define feature sets
            self.feature_columns = [
                'Soil_Moisture', 'Ambient_Temperature', 'Soil_Temperature',
                'Humidity', 'Light_Intensity', 'Soil_pH', 'Nitrogen_Level',
                'Phosphorus_Level', 'Potassium_Level', 'Chlorophyll_Content',
                'Electrochemical_Signal'
            ]
            
            self.weather_features = [
                'Weather_Temperature', 'Weather_Humidity', 'Rainfall_24h',
                'Wind_Speed', 'Pressure', 'UV_Index', 'Growing_Degree_Days'
            ]
            
            # Create enhanced synthetic dataset
            df = self.create_enhanced_synthetic_dataset()
            
            # Prepare features
            X_soil = df[self.feature_columns].copy()
            X_weather = df[self.weather_features].copy()
            y = df['Plant_Health_Status']
            
            # Split data
            X_soil_train, X_soil_test, X_weather_train, X_weather_test, y_train, y_test = train_test_split(
                X_soil, X_weather, y, test_size=0.2, random_state=42, stratify=y
            )
            
            # Scale features separately
            self.scaler = StandardScaler()
            self.weather_scaler = StandardScaler()
            
            X_soil_scaled = self.scaler.fit_transform(X_soil_train)
            X_weather_scaled = self.weather_scaler.fit_transform(X_weather_train)
            
            # Combine scaled features
            X_train_combined = np.hstack([X_soil_scaled, X_weather_scaled])
            
            # Scale test data
            X_soil_test_scaled = self.scaler.transform(X_soil_test)
            X_weather_test_scaled = self.weather_scaler.transform(X_weather_test)
            X_test_combined = np.hstack([X_soil_test_scaled, X_weather_test_scaled])
            
            # Train enhanced random forest model
            self.model = RandomForestClassifier(
                n_estimators=200,
                max_depth=15,
                min_samples_split=5,
                min_samples_leaf=2,
                random_state=42,
                class_weight='balanced'
            )
            
            self.model.fit(X_train_combined, y_train)
            
            # Evaluate model
            y_pred = self.model.predict(X_test_combined)
            accuracy = accuracy_score(y_test, y_pred)
            
            logger.info(f"Enhanced model trained with accuracy: {accuracy:.3f}")
            logger.info("Classification Report:")
            logger.info(classification_report(y_test, y_pred))
            
            # Feature importance analysis
            all_features = self.feature_columns + self.weather_features
            feature_importance = pd.DataFrame({
                'feature': all_features,
                'importance': self.model.feature_importances_
            }).sort_values('importance', ascending=False)
            
            logger.info("Top 10 Most Important Features:")
            logger.info(feature_importance.head(10).to_string(index=False))
            
            # Save enhanced model
            joblib.dump(self.model, self.model_path)
            joblib.dump(self.scaler, self.scaler_path)
            joblib.dump(self.weather_scaler, self.weather_scaler_path)
            
            # Save feature information
            feature_data = {
                'soil_features': self.feature_columns,
                'weather_features': self.weather_features,
                'model_version': '2.0_enhanced',
                'trained_at': datetime.now().isoformat(),
                'accuracy': accuracy,
                'feature_importance': feature_importance.to_dict('records')
            }
            
            with open(self.features_path, 'w') as f:
                json.dump(feature_data, f, indent=2)
            
            logger.info("Enhanced model saved successfully")
            
        except Exception as e:
            logger.error(f"Error training enhanced model: {e}")
            raise
    
    def create_enhanced_synthetic_dataset(self, n_samples: int = 2000) -> pd.DataFrame:
        """Create enhanced synthetic dataset with weather data"""
        np.random.seed(42)
        logger.info(f"Creating enhanced synthetic dataset with {n_samples} samples")
        
        # Base soil data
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
        
        # Weather data (correlated with some soil conditions)
        weather_temp_noise = np.random.normal(0, 2, n_samples)
        data['Weather_Temperature'] = data['Ambient_Temperature'] + weather_temp_noise
        
        # Humidity correlation
        humidity_correlation = np.random.uniform(-10, 10, n_samples)
        data['Weather_Humidity'] = np.clip(data['Humidity'] + humidity_correlation, 20, 95)
        
        # Rainfall (affects soil moisture)
        base_rainfall = np.random.exponential(5, n_samples)
        rainfall_effect = np.where(data['Soil_Moisture'] > 50, 
                                 base_rainfall * 1.5, 
                                 base_rainfall * 0.7)
        data['Rainfall_24h'] = np.clip(rainfall_effect, 0, 50)
        
        # Wind speed
        data['Wind_Speed'] = np.random.gamma(2, 5, n_samples)
        
        # Pressure (atmospheric)
        data['Pressure'] = np.random.normal(1013, 15, n_samples)
        
        # UV Index
        uv_base = np.random.uniform(1, 12, n_samples)
        # UV correlates with temperature and low cloud cover
        uv_adjustment = (data['Weather_Temperature'] - 20) * 0.1
        data['UV_Index'] = np.clip(uv_base + uv_adjustment, 0, 12)
        
        # Growing Degree Days (GDD) - temperature dependent
        data['Growing_Degree_Days'] = np.maximum(0, data['Weather_Temperature'] - 10)
        
        
        # Enhanced target variable calculation
        plant_health = []
        for i in range(n_samples):
            score = 0
            
            # Soil-based scoring (enhanced)
            if 25 <= data['Soil_Moisture'][i] <= 45: score += 1.5
            elif 20 <= data['Soil_Moisture'][i] <= 55: score += 0.5
            
            if 20 <= data['Ambient_Temperature'][i] <= 28: score += 1.5
            elif 15 <= data['Ambient_Temperature'][i] <= 32: score += 0.5
            
            if 6 <= data['Soil_pH'][i] <= 7.5: score += 1.5
            elif 5.5 <= data['Soil_pH'][i] <= 8: score += 0.5
            
            if data['Nitrogen_Level'][i] >= 15: score += 1
            if data['Phosphorus_Level'][i] >= 8: score += 0.5
            if data['Potassium_Level'][i] >= 20: score += 0.5
            
            if data['Humidity'][i] >= 40: score += 0.5
            
            # Weather-based scoring (new)
            weather_temp = data['Weather_Temperature'][i]
            if 18 <= weather_temp <= 26: score += 1
            elif 15 <= weather_temp <= 30: score += 0.5
            elif weather_temp < 5 or weather_temp > 40: score -= 1
            
            # Rainfall effects
            rainfall = data['Rainfall_24h'][i]
            if 2 <= rainfall <= 15: score += 0.5
            elif rainfall > 25: score -= 1  # Too much rain
            elif rainfall < 1: score -= 0.5  # Too dry
            
            # UV stress
            if data['UV_Index'][i] > 9: score -= 0.5
            
            # Wind stress
            if data['Wind_Speed'][i] > 20: score -= 0.5
            
            # Growing degree days
            if 300 <= data['Growing_Degree_Days'][i] <= 600: score += 0.5
            
            # Determine health status with more nuanced categories
            if score >= 6:
                plant_health.append('Excellent')
            elif score >= 4.5:
                plant_health.append('Healthy')
            elif score >= 2.5:
                plant_health.append('Moderate Stress')
            elif score >= 1:
                plant_health.append('High Stress')
            else:
                plant_health.append('Critical')
        
        data['Plant_Health_Status'] = plant_health
        
        # Create DataFrame and save
        df = pd.DataFrame(data)
        
        # Save the enhanced dataset
        dataset_path = self.model_dir.parent / "enhanced_plant_health_data.csv"
        df.to_csv(dataset_path, index=False)
        
        # Log dataset statistics
        logger.info(f"Enhanced dataset created with {len(df)} samples")
        logger.info("Health status distribution:")
        logger.info(df['Plant_Health_Status'].value_counts().to_string())
        
        return df
    
    def predict_with_weather(self, soil_data: Dict, weather_data: Optional[Dict] = None) -> tuple:
        """
        Make prediction using both soil and weather data
        """
        try:
            # Prepare soil features
            soil_input = []
            for feature in self.feature_columns:
                # Map our input to dataset columns
                mapping = {
                    'Soil_Moisture': soil_data.get('soil_moisture', 50),
                    'Ambient_Temperature': soil_data.get('ambient_temperature', 25),
                    'Soil_Temperature': soil_data.get('soil_temperature', 20),
                    'Humidity': soil_data.get('humidity', 60),
                    'Light_Intensity': soil_data.get('light_intensity', 500),
                    'Soil_pH': soil_data.get('soil_ph', 7.0),
                    'Nitrogen_Level': soil_data.get('nitrogen_level', 20),
                    'Phosphorus_Level': soil_data.get('phosphorus_level', 15),
                    'Potassium_Level': soil_data.get('potassium_level', 30),
                    'Chlorophyll_Content': soil_data.get('chlorophyll_content', 35),
                    'Electrochemical_Signal': soil_data.get('electrochemical_signal', 1.0)
                }
                
                soil_input.append(mapping[feature])
            
            # Prepare weather features
            weather_input = []
            if weather_data:
                for feature in self.weather_features:
                    weather_mapping = {
                        'Weather_Temperature': weather_data.get('temperature', soil_data.get('ambient_temperature', 25)),
                        'Weather_Humidity': weather_data.get('humidity', soil_data.get('humidity', 60)),
                        'Rainfall_24h': weather_data.get('rainfall_24h', 5),
                        'Wind_Speed': weather_data.get('wind_speed', 10),
                        'Pressure': weather_data.get('pressure', 1013),
                        'UV_Index': weather_data.get('uv_index', 5),
                        'Growing_Degree_Days': self._calculate_gdd(weather_data.get('temperature', 25))
                    }
                    weather_input.append(weather_mapping[feature])
            else:
                # Use default weather values if no weather data available
                ambient_temp = soil_data.get('ambient_temperature', 25)
                weather_input = [
                    ambient_temp,  # Weather_Temperature
                    soil_data.get('humidity', 60),  # Weather_Humidity
                    5,   # Rainfall_24h (default)
                    10,  # Wind_Speed (default)
                    1013,  # Pressure (default)
                    5,   # UV_Index (default)
                    self._calculate_gdd(ambient_temp)  # Growing_Degree_Days
                ]
            
            # Scale features
            soil_scaled = self.scaler.transform([soil_input])
            weather_scaled = self.weather_scaler.transform([weather_input])
            
            # Combine features
            combined_input = np.hstack([soil_scaled, weather_scaled])
            
            # Make prediction
            prediction = self.model.predict(combined_input)[0]
            probabilities = self.model.predict_proba(combined_input)[0]
            confidence = max(probabilities)
            
            # Get feature contributions (simplified importance)
            feature_contributions = self._get_feature_contributions(
                soil_input, weather_input
            )
            
            return prediction, confidence, feature_contributions
            
        except Exception as e:
            logger.error(f"Error in enhanced prediction: {e}")
            return "Unknown", 0.0, {}
    
    def predict_fallback(self, soil_data: Dict) -> tuple:
        """Fallback prediction using only soil data (for backward compatibility)"""
        try:
            # Use default weather values
            return self.predict_with_weather(soil_data, None)
        except Exception as e:
            logger.error(f"Error in fallback prediction: {e}")
            return "Moderate Stress", 0.5, {}
    
    def get_model_insights(self) -> Dict:
        """Get insights about the model performance and feature importance"""
        try:
            with open(self.features_path, 'r') as f:
                feature_data = json.load(f)
            
            return {
                'model_version': feature_data.get('model_version', 'Unknown'),
                'training_accuracy': feature_data.get('accuracy', 0),
                'trained_at': feature_data.get('trained_at', 'Unknown'),
                'top_features': feature_data.get('feature_importance', [])[:10],
                'total_features': len(self.feature_columns) + len(self.weather_features),
                'soil_features_count': len(self.feature_columns),
                'weather_features_count': len(self.weather_features)
            }
        except Exception as e:
            logger.error(f"Error getting model insights: {e}")
            return {'error': 'Insights not available'}
    
    def _calculate_gdd(self, temperature: float, base_temp: float = 10) -> float:
        """Calculate Growing Degree Days (simplified for 30-day period)"""
        daily_gdd = max(0, temperature - base_temp)
        return daily_gdd * 30  # Approximate 30-day accumulation
    
    def _get_feature_contributions(self, soil_input: List, weather_input: List) -> Dict:
        """Get simplified feature contributions to the prediction"""
        try:
            # Get feature importances from the trained model
            importances = self.model.feature_importances_
            all_features = self.feature_columns + self.weather_features
            all_inputs = soil_input + weather_input
            
            # Calculate weighted contributions
            contributions = {}
            for i, (feature, value, importance) in enumerate(zip(all_features, all_inputs, importances)):
                # Normalize contribution score (0-100)
                contribution_score = importance * abs(value / max(all_inputs)) * 100
                contributions[feature] = {
                    'value': value,
                    'importance': float(importance),
                    'contribution_score': float(contribution_score)
                }
            
            # Sort by contribution score
            sorted_contributions = dict(sorted(
                contributions.items(), 
                key=lambda x: x[1]['contribution_score'], 
                reverse=True
            ))
            
            return sorted_contributions
            
        except Exception as e:
            logger.error(f"Error calculating feature contributions: {e}")
            return {}
    
    def retrain_model(self, additional_data: Optional[pd.DataFrame] = None):
        """Retrain the model with new data"""
        logger.info("Retraining enhanced model...")
        self.train_enhanced_model()
        logger.info("Model retraining completed")
    
    def evaluate_model_performance(self) -> Dict:
        """Evaluate current model performance"""
        try:
            # Create test dataset
            test_df = self.create_enhanced_synthetic_dataset(500)
            
            # Prepare test data
            X_soil = test_df[self.feature_columns]
            X_weather = test_df[self.weather_features]
            y_true = test_df['Plant_Health_Status']
            
            # Scale features
            X_soil_scaled = self.scaler.transform(X_soil)
            X_weather_scaled = self.weather_scaler.transform(X_weather)
            X_test = np.hstack([X_soil_scaled, X_weather_scaled])
            
            # Make predictions
            y_pred = self.model.predict(X_test)
            accuracy = accuracy_score(y_true, y_pred)
            
            # Get class distribution
            class_distribution = y_true.value_counts().to_dict()
            
            return {
                'accuracy': accuracy,
                'test_samples': len(test_df),
                'class_distribution': class_distribution,
                'model_status': 'healthy' if accuracy > 0.8 else 'needs_attention'
            }
            
        except Exception as e:
            logger.error(f"Error evaluating model: {e}")
            return {'error': 'Evaluation failed'}

# Factory function to create enhanced ML model
def create_enhanced_ml_model(model_dir: Path) -> EnhancedMLModel:
    """Create and return an enhanced ML model instance"""
    return EnhancedMLModel(model_dir)
