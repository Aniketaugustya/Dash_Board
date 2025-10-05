#!/usr/bin/env python3
"""
Test script for enhanced weather forecasting and crop recommendation features
"""

import asyncio
import json
import sys
import os
from pathlib import Path

# Add the current directory to Python path
sys.path.append(str(Path(__file__).parent))

from services.weather_service import WeatherService
from services.location_service import LocationService
from services.crop_recommendation_service import CropRecommendationService
from services.fertilizer_recommendation_service import FertilizerRecommendationService
from ml_models.enhanced_ml_model import EnhancedMLModel

async def test_weather_service():
    """Test weather service functionality"""
    print("🌤️  Testing Weather Service...")
    weather_service = WeatherService()
    
    # Test coordinates (New York City)
    lat, lon = 40.7128, -74.0060
    
    try:
        # Test current weather
        current_weather = await weather_service.get_weather_by_coordinates(lat, lon)
        print(f"✅ Current weather retrieved: {current_weather.get('temperature', 'N/A')}°C")
        
        # Test forecast
        forecast = await weather_service.get_weather_forecast(lat, lon, days=3)
        print(f"✅ Weather forecast retrieved: {len(forecast or [])} days")
        
        # Test location info
        location_info = await weather_service.get_location_info(lat, lon)
        print(f"✅ Location info retrieved: {location_info.get('address', 'N/A')[:50]}...")
        
        return True
    except Exception as e:
        print(f"❌ Weather service test failed: {e}")
        return False

async def test_location_service():
    """Test location service functionality"""
    print("\n📍 Testing Location Service...")
    location_service = LocationService()
    
    lat, lon = 40.7128, -74.0060
    
    try:
        # Test location details
        location_details = await location_service.get_location_details(lat, lon)
        print(f"✅ Location details retrieved: {location_details.get('address', {}).get('city', 'N/A')}")
        
        # Test location search
        search_results = await location_service.search_locations("New York", limit=3)
        print(f"✅ Location search completed: {len(search_results)} results")
        
        # Test regional crop recommendations
        regional_crops = await location_service.get_regional_crop_recommendations(lat, lon)
        print(f"✅ Regional crop recommendations: {len(regional_crops.get('suitable_crops', []))} crops")
        
        return True
    except Exception as e:
        print(f"❌ Location service test failed: {e}")
        return False

def test_enhanced_ml_model():
    """Test enhanced ML model functionality"""
    print("\n🤖 Testing Enhanced ML Model...")
    
    try:
        model_dir = Path("ml_models")
        enhanced_model = EnhancedMLModel(model_dir)
        
        # Test soil data
        soil_data = {
            'soil_moisture': 45,
            'ambient_temperature': 25,
            'soil_temperature': 22,
            'humidity': 65,
            'light_intensity': 600,
            'soil_ph': 6.8,
            'nitrogen_level': 25,
            'phosphorus_level': 15,
            'potassium_level': 35,
            'chlorophyll_content': 38,
            'electrochemical_signal': 1.2
        }
        
        # Test weather data
        weather_data = {
            'temperature': 24,
            'humidity': 70,
            'rainfall_24h': 2.5,
            'wind_speed': 12,
            'pressure': 1015,
            'uv_index': 6
        }
        
        # Test prediction
        prediction, confidence, contributions = enhanced_model.predict_with_weather(soil_data, weather_data)
        print(f"✅ Enhanced prediction: {prediction} (confidence: {confidence:.2f})")
        print(f"✅ Feature contributions: {len(contributions)} features analyzed")
        
        # Test model insights
        insights = enhanced_model.get_model_insights()
        print(f"✅ Model insights retrieved: {insights.get('model_version', 'N/A')}")
        
        return True
    except Exception as e:
        print(f"❌ Enhanced ML model test failed: {e}")
        return False

def test_crop_recommendation_service():
    """Test crop recommendation service"""
    print("\n🌾 Testing Crop Recommendation Service...")
    
    try:
        crop_service = CropRecommendationService()
        
        # Sample data
        soil_data = {
            'ph': 6.8,
            'nitrogen': 25,
            'phosphorus': 15,
            'potassium': 35,
            'organic_matter': 3.5,
            'moisture': 45,
            'temperature': 22,
            'salinity': 0.5
        }
        
        weather_data = {
            'temperature': 25,
            'humidity': 65,
            'rainfall_annual': 800,
            'sunshine_hours': 6,
            'wind_speed': 10,
            'frost_risk': False
        }
        
        location_data = {
            'latitude': 40.7128,
            'longitude': -74.0060,
            'climate_zone': 'temperate'
        }
        
        # Test crop recommendations
        recommendations = crop_service.recommend_crops(soil_data, weather_data, location_data)
        print(f"✅ Crop recommendations: {len(recommendations)} crops suggested")
        
        if recommendations:
            top_crop = recommendations[0]
            print(f"✅ Top recommendation: {top_crop.crop_name} (score: {top_crop.suitability_score:.1f})")
        
        # Test seasonal recommendations
        seasonal_recs = crop_service.get_seasonal_recommendations(soil_data, weather_data, location_data)
        print(f"✅ Seasonal recommendations: {len(seasonal_recs)} seasons covered")
        
        return True
    except Exception as e:
        print(f"❌ Crop recommendation service test failed: {e}")
        return False

def test_fertilizer_recommendation_service():
    """Test fertilizer recommendation service"""
    print("\n🧪 Testing Fertilizer Recommendation Service...")
    
    try:
        fertilizer_service = FertilizerRecommendationService()
        
        # Sample soil data
        soil_data = {
            'soil_ph': 6.5,
            'nitrogen_level': 15,  # Low nitrogen
            'phosphorus_level': 8,  # Low phosphorus
            'potassium_level': 30,  # Good potassium
            'organic_matter': 2.5,
            'moisture': 40
        }
        
        # Test comprehensive fertilizer plan
        fertilizer_plan = fertilizer_service.get_comprehensive_fertilizer_plan(
            soil_data=soil_data,
            crop_type='tomato',
            field_size=1.0
        )
        
        print(f"✅ Fertilizer plan generated")
        print(f"✅ Nutrient deficiencies found: {len(fertilizer_plan.get('nutrient_deficiencies', []))}")
        print(f"✅ Fertilizer recommendations: {len(fertilizer_plan.get('fertilizer_recommendations', []))}")
        
        # Test organic alternatives
        organic_alternatives = fertilizer_service.get_organic_fertilizer_alternatives(soil_data, 'tomato')
        print(f"✅ Organic alternatives: {len(organic_alternatives)} options")
        
        return True
    except Exception as e:
        print(f"❌ Fertilizer recommendation service test failed: {e}")
        return False

async def run_all_tests():
    """Run all tests sequentially"""
    print("🚀 Starting Enhanced Features Test Suite")
    print("=" * 50)
    
    # Store test results
    test_results = {}
    
    # Run tests
    test_results['weather'] = await test_weather_service()
    test_results['location'] = await test_location_service()
    test_results['enhanced_ml'] = test_enhanced_ml_model()
    test_results['crop_recommendations'] = test_crop_recommendation_service()
    test_results['fertilizer_recommendations'] = test_fertilizer_recommendation_service()
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 TEST RESULTS SUMMARY")
    print("=" * 50)
    
    passed = sum(test_results.values())
    total = len(test_results)
    
    for test_name, result in test_results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name.replace('_', ' ').title():<30} {status}")
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All enhanced features are working correctly!")
        print("\n📋 Next Steps:")
        print("1. Get OpenWeatherMap API key: https://openweathermap.org/api")
        print("2. Add API key to .env file as OPENWEATHER_API_KEY")
        print("3. Test the comprehensive analysis endpoint")
        print("4. Explore the weather dashboard in the frontend")
    else:
        print("\n⚠️  Some tests failed. Please check the error messages above.")
        print("\n🔧 Common Solutions:")
        print("- Ensure all dependencies are installed")
        print("- Check .env file configuration")
        print("- Verify internet connectivity for external APIs")
    
    return passed == total

if __name__ == "__main__":
    # Run the test suite
    success = asyncio.run(run_all_tests())
    sys.exit(0 if success else 1)