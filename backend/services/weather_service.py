import os
import requests
import logging
from typing import Dict, Optional, Tuple, List
from datetime import datetime, timedelta
import pytz
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut, GeocoderServiceError

logger = logging.getLogger(__name__)

class WeatherService:
    """
    Weather service for fetching current weather and forecasts
    Supports OpenWeatherMap API and includes location services
    """
    
    def __init__(self):
        # OpenWeatherMap API key (you need to get this from https://openweathermap.org/api)
        self.api_key = os.environ.get('OPENWEATHER_API_KEY', 'demo_key')
        self.base_url = "https://api.openweathermap.org/data/2.5"
        self.geocoder = Nominatim(user_agent="SoilAnalysisPro/1.0")
        
        # Cache for location data (to avoid repeated API calls)
        self._location_cache = {}
        
    async def get_weather_by_coordinates(self, lat: float, lon: float) -> Optional[Dict]:
        """
        Get current weather data by coordinates
        """
        try:
            url = f"{self.base_url}/weather"
            params = {
                'lat': lat,
                'lon': lon,
                'appid': self.api_key,
                'units': 'metric'
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            weather_data = response.json()
            return self._format_weather_data(weather_data)
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching weather data: {e}")
            return self._get_fallback_weather_data(lat, lon)
    
    async def get_weather_forecast(self, lat: float, lon: float, days: int = 5) -> Optional[List[Dict]]:
        """
        Get weather forecast for specified days
        """
        try:
            url = f"{self.base_url}/forecast"
            params = {
                'lat': lat,
                'lon': lon,
                'appid': self.api_key,
                'units': 'metric'
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            forecast_data = response.json()
            return self._format_forecast_data(forecast_data, days)
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching forecast data: {e}")
            return self._get_fallback_forecast_data(lat, lon, days)
    
    async def get_location_info(self, lat: float, lon: float) -> Optional[Dict]:
        """
        Get detailed location information using reverse geocoding
        """
        cache_key = f"{lat:.2f},{lon:.2f}"
        
        if cache_key in self._location_cache:
            return self._location_cache[cache_key]
            
        try:
            location = self.geocoder.reverse((lat, lon), timeout=10)
            
            if location:
                location_data = {
                    'address': location.address,
                    'city': self._extract_address_component(location.raw, 'city'),
                    'state': self._extract_address_component(location.raw, 'state'),
                    'country': self._extract_address_component(location.raw, 'country'),
                    'country_code': self._extract_address_component(location.raw, 'country_code'),
                    'postal_code': self._extract_address_component(location.raw, 'postcode'),
                    'latitude': lat,
                    'longitude': lon,
                    'timezone': self._estimate_timezone(lat, lon)
                }
                
                self._location_cache[cache_key] = location_data
                return location_data
                
        except (GeocoderTimedOut, GeocoderServiceError) as e:
            logger.error(f"Geocoding error: {e}")
            
        return self._get_fallback_location_info(lat, lon)
    
    async def search_location(self, query: str) -> Optional[List[Dict]]:
        """
        Search for locations by name/address
        """
        try:
            locations = self.geocoder.geocode(query, exactly_one=False, limit=5, timeout=10)
            
            if locations:
                results = []
                for location in locations:
                    results.append({
                        'address': location.address,
                        'latitude': location.latitude,
                        'longitude': location.longitude,
                        'display_name': location.address
                    })
                return results
                
        except (GeocoderTimedOut, GeocoderServiceError) as e:
            logger.error(f"Location search error: {e}")
            
        return []
    
    def get_agricultural_weather_analysis(self, weather_data: Dict, soil_data: Dict = None) -> Dict:
        """
        Analyze weather data for agricultural implications
        """
        if not weather_data:
            return {}
            
        current_temp = weather_data.get('temperature', 25)
        humidity = weather_data.get('humidity', 60)
        rainfall = weather_data.get('rainfall_24h', 0)
        wind_speed = weather_data.get('wind_speed', 5)
        
        analysis = {
            'growing_conditions': self._analyze_growing_conditions(current_temp, humidity, rainfall),
            'irrigation_recommendation': self._get_irrigation_recommendation(rainfall, humidity, current_temp),
            'pest_disease_risk': self._assess_pest_disease_risk(current_temp, humidity, rainfall),
            'optimal_activities': self._suggest_farm_activities(weather_data),
            'weather_stress_factors': self._identify_stress_factors(weather_data)
        }
        
        # Include soil-weather interaction analysis if soil data available
        if soil_data:
            analysis['soil_weather_interaction'] = self._analyze_soil_weather_interaction(
                weather_data, soil_data
            )
            
        return analysis
    
    def _format_weather_data(self, data: Dict) -> Dict:
        """Format raw weather API data"""
        try:
            return {
                'temperature': round(data['main']['temp'], 1),
                'feels_like': round(data['main']['feels_like'], 1),
                'humidity': data['main']['humidity'],
                'pressure': data['main']['pressure'],
                'visibility': data.get('visibility', 10000) / 1000,  # Convert to km
                'uv_index': data.get('uvi', 0),
                'wind_speed': data['wind']['speed'],
                'wind_direction': data['wind'].get('deg', 0),
                'weather_condition': data['weather'][0]['main'],
                'weather_description': data['weather'][0]['description'],
                'weather_icon': data['weather'][0]['icon'],
                'cloudiness': data['clouds']['all'],
                'rainfall_1h': data.get('rain', {}).get('1h', 0),
                'rainfall_24h': data.get('rain', {}).get('3h', 0) * 8,  # Estimate 24h from 3h
                'sunrise': datetime.fromtimestamp(data['sys']['sunrise']).isoformat(),
                'sunset': datetime.fromtimestamp(data['sys']['sunset']).isoformat(),
                'timestamp': datetime.fromtimestamp(data['dt']).isoformat(),
                'location': {
                    'name': data['name'],
                    'country': data['sys']['country']
                }
            }
        except KeyError as e:
            logger.error(f"Error formatting weather data: {e}")
            return self._get_fallback_weather_data(0, 0)
    
    def _format_forecast_data(self, data: Dict, days: int) -> List[Dict]:
        """Format forecast data for specified days"""
        try:
            forecasts = []
            forecast_list = data['list'][:days * 8]  # 8 forecasts per day (3-hour intervals)
            
            daily_data = {}
            for item in forecast_list:
                date = datetime.fromtimestamp(item['dt']).strftime('%Y-%m-%d')
                
                if date not in daily_data:
                    daily_data[date] = {
                        'temperatures': [],
                        'humidity': [],
                        'rainfall': 0,
                        'conditions': []
                    }
                
                daily_data[date]['temperatures'].append(item['main']['temp'])
                daily_data[date]['humidity'].append(item['main']['humidity'])
                daily_data[date]['rainfall'] += item.get('rain', {}).get('3h', 0)
                daily_data[date]['conditions'].append(item['weather'][0]['main'])
            
            for date, day_data in daily_data.items():
                forecasts.append({
                    'date': date,
                    'min_temp': round(min(day_data['temperatures']), 1),
                    'max_temp': round(max(day_data['temperatures']), 1),
                    'avg_humidity': round(sum(day_data['humidity']) / len(day_data['humidity'])),
                    'total_rainfall': round(day_data['rainfall'], 1),
                    'dominant_condition': max(set(day_data['conditions']), key=day_data['conditions'].count)
                })
            
            return forecasts[:days]
            
        except (KeyError, IndexError) as e:
            logger.error(f"Error formatting forecast data: {e}")
            return self._get_fallback_forecast_data(0, 0, days)
    
    def _extract_address_component(self, raw_data: Dict, component: str) -> Optional[str]:
        """Extract specific address component from geocoding result"""
        try:
            address = raw_data.get('address', {})
            
            component_map = {
                'city': ['city', 'town', 'village', 'municipality'],
                'state': ['state', 'province', 'region'],
                'country': ['country'],
                'country_code': ['country_code'],
                'postcode': ['postcode', 'postal_code']
            }
            
            for key in component_map.get(component, [component]):
                if key in address:
                    return address[key]
                    
        except Exception as e:
            logger.error(f"Error extracting address component {component}: {e}")
            
        return None
    
    def _estimate_timezone(self, lat: float, lon: float) -> str:
        """
        Estimate timezone based on coordinates
        Simple estimation based on longitude
        """
        try:
            # Simple timezone estimation (longitude-based)
            offset_hours = int(lon / 15)
            if -12 <= offset_hours <= 12:
                return f"UTC{offset_hours:+d}"
        except Exception:
            pass
        return "UTC+0"
    
    def _analyze_growing_conditions(self, temp: float, humidity: float, rainfall: float) -> Dict:
        """Analyze current growing conditions"""
        conditions = {'score': 0, 'status': 'Poor', 'factors': []}
        
        # Temperature analysis
        if 15 <= temp <= 30:
            conditions['score'] += 30
            conditions['factors'].append('Optimal temperature range')
        elif 10 <= temp <= 35:
            conditions['score'] += 20
            conditions['factors'].append('Acceptable temperature')
        else:
            conditions['factors'].append('Temperature stress conditions')
        
        # Humidity analysis
        if 40 <= humidity <= 70:
            conditions['score'] += 25
            conditions['factors'].append('Good humidity levels')
        elif 30 <= humidity <= 80:
            conditions['score'] += 15
            conditions['factors'].append('Acceptable humidity')
        else:
            conditions['factors'].append('Humidity stress')
        
        # Rainfall analysis
        if 0 <= rainfall <= 5:
            conditions['score'] += 20
            conditions['factors'].append('Adequate moisture conditions')
        elif rainfall > 10:
            conditions['score'] += 10
            conditions['factors'].append('High rainfall - monitor drainage')
        
        # Overall status
        if conditions['score'] >= 60:
            conditions['status'] = 'Excellent'
        elif conditions['score'] >= 40:
            conditions['status'] = 'Good'
        elif conditions['score'] >= 20:
            conditions['status'] = 'Fair'
        
        return conditions
    
    def _get_irrigation_recommendation(self, rainfall: float, humidity: float, temp: float) -> Dict:
        """Provide irrigation recommendations"""
        recommendation = {
            'action': 'monitor',
            'urgency': 'low',
            'details': ''
        }
        
        if rainfall < 1 and humidity < 40 and temp > 28:
            recommendation.update({
                'action': 'irrigate_immediately',
                'urgency': 'high',
                'details': 'Low rainfall, low humidity, and high temperature indicate immediate irrigation need'
            })
        elif rainfall < 2 and humidity < 50:
            recommendation.update({
                'action': 'irrigate_soon',
                'urgency': 'medium',
                'details': 'Consider irrigation within 24-48 hours'
            })
        elif rainfall > 10:
            recommendation.update({
                'action': 'avoid_irrigation',
                'urgency': 'low',
                'details': 'Sufficient rainfall - avoid over-watering'
            })
        
        return recommendation
    
    def _assess_pest_disease_risk(self, temp: float, humidity: float, rainfall: float) -> Dict:
        """Assess pest and disease risk based on weather"""
        risk = {'level': 'low', 'factors': [], 'preventive_measures': []}
        
        risk_score = 0
        
        # High humidity increases disease risk
        if humidity > 80:
            risk_score += 30
            risk['factors'].append('High humidity favors fungal diseases')
            risk['preventive_measures'].append('Improve air circulation')
        
        # Temperature and rainfall combination
        if 20 <= temp <= 28 and humidity > 70:
            risk_score += 25
            risk['factors'].append('Optimal conditions for pest reproduction')
            risk['preventive_measures'].append('Monitor for pest activity')
        
        # Continuous rainfall
        if rainfall > 15:
            risk_score += 20
            risk['factors'].append('Excessive moisture increases disease risk')
            risk['preventive_measures'].append('Ensure proper drainage')
        
        # Set risk level
        if risk_score >= 50:
            risk['level'] = 'high'
        elif risk_score >= 25:
            risk['level'] = 'medium'
        
        return risk
    
    def _suggest_farm_activities(self, weather_data: Dict) -> List[str]:
        """Suggest optimal farm activities based on weather"""
        activities = []
        
        temp = weather_data.get('temperature', 25)
        rainfall = weather_data.get('rainfall_24h', 0)
        wind_speed = weather_data.get('wind_speed', 5)
        weather_condition = weather_data.get('weather_condition', 'Clear')
        
        if rainfall < 1 and weather_condition in ['Clear', 'Partly Cloudy']:
            if temp < 30:
                activities.extend(['Field cultivation', 'Planting', 'Harvesting'])
            activities.extend(['Irrigation', 'Fertilizer application'])
        
        if wind_speed < 10 and weather_condition in ['Clear']:
            activities.append('Spray applications (pesticides/fertilizers)')
        
        if rainfall > 5:
            activities.extend(['Indoor activities', 'Equipment maintenance'])
        
        return activities
    
    def _identify_stress_factors(self, weather_data: Dict) -> List[str]:
        """Identify weather-related stress factors for crops"""
        stress_factors = []
        
        temp = weather_data.get('temperature', 25)
        humidity = weather_data.get('humidity', 60)
        wind_speed = weather_data.get('wind_speed', 5)
        rainfall = weather_data.get('rainfall_24h', 0)
        
        if temp > 35:
            stress_factors.append('Heat stress - consider shade or cooling measures')
        elif temp < 10:
            stress_factors.append('Cold stress - protect sensitive crops')
        
        if humidity < 30:
            stress_factors.append('Low humidity stress - increase irrigation frequency')
        elif humidity > 90:
            stress_factors.append('High humidity stress - improve ventilation')
        
        if wind_speed > 25:
            stress_factors.append('Wind stress - provide windbreaks')
        
        if rainfall > 25:
            stress_factors.append('Waterlogging risk - ensure proper drainage')
        
        return stress_factors
    
    def _analyze_soil_weather_interaction(self, weather_data: Dict, soil_data: Dict) -> Dict:
        """Analyze interaction between soil and weather conditions"""
        interaction = {
            'nutrient_availability': 'normal',
            'soil_temperature_effect': 'neutral',
            'moisture_status': 'adequate',
            'recommendations': []
        }
        
        soil_ph = soil_data.get('soil_ph', 7.0)
        soil_moisture = soil_data.get('soil_moisture', 50)
        weather_temp = weather_data.get('temperature', 25)
        rainfall = weather_data.get('rainfall_24h', 0)
        
        # Nutrient availability analysis
        if weather_temp > 30 and soil_ph > 8:
            interaction['nutrient_availability'] = 'reduced'
            interaction['recommendations'].append('High temperature + alkaline soil reduces nutrient uptake')
        
        # Soil temperature effects
        if weather_temp < 15:
            interaction['soil_temperature_effect'] = 'inhibited'
            interaction['recommendations'].append('Cold weather slows soil microbial activity')
        elif weather_temp > 35:
            interaction['soil_temperature_effect'] = 'stressed'
            interaction['recommendations'].append('High temperature may damage soil organisms')
        
        # Moisture interaction
        combined_moisture = (soil_moisture + (rainfall * 2)) / 2
        if combined_moisture < 30:
            interaction['moisture_status'] = 'deficit'
            interaction['recommendations'].append('Combined soil and weather indicate water stress')
        elif combined_moisture > 80:
            interaction['moisture_status'] = 'excess'
            interaction['recommendations'].append('Risk of waterlogging - monitor drainage')
        
        return interaction
    
    def _get_fallback_weather_data(self, lat: float, lon: float) -> Dict:
        """Provide fallback weather data when API fails"""
        return {
            'temperature': 25.0,
            'feels_like': 27.0,
            'humidity': 60,
            'pressure': 1013,
            'visibility': 10.0,
            'uv_index': 5,
            'wind_speed': 10.0,
            'wind_direction': 180,
            'weather_condition': 'Clear',
            'weather_description': 'clear sky',
            'weather_icon': '01d',
            'cloudiness': 20,
            'rainfall_1h': 0,
            'rainfall_24h': 0,
            'sunrise': datetime.now().replace(hour=6, minute=0).isoformat(),
            'sunset': datetime.now().replace(hour=18, minute=0).isoformat(),
            'timestamp': datetime.now().isoformat(),
            'location': {'name': 'Unknown', 'country': 'Unknown'},
            'is_fallback': True
        }
    
    def _get_fallback_forecast_data(self, lat: float, lon: float, days: int) -> List[Dict]:
        """Provide fallback forecast data when API fails"""
        forecasts = []
        base_date = datetime.now()
        
        for i in range(days):
            forecast_date = base_date + timedelta(days=i)
            forecasts.append({
                'date': forecast_date.strftime('%Y-%m-%d'),
                'min_temp': 20.0,
                'max_temp': 30.0,
                'avg_humidity': 60,
                'total_rainfall': 0.0,
                'dominant_condition': 'Clear',
                'is_fallback': True
            })
        
        return forecasts
    
    def _get_fallback_location_info(self, lat: float, lon: float) -> Dict:
        """Provide fallback location info when geocoding fails"""
        return {
            'address': f'Location at {lat:.2f}, {lon:.2f}',
            'city': 'Unknown',
            'state': 'Unknown',
            'country': 'Unknown',
            'country_code': 'UN',
            'postal_code': None,
            'latitude': lat,
            'longitude': lon,
            'timezone': self._estimate_timezone(lat, lon),
            'is_fallback': True
        }

# Singleton instance
weather_service = WeatherService()