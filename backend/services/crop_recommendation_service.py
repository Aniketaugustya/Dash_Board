import logging
import json
import os
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
import numpy as np
from dataclasses import dataclass, asdict

logger = logging.getLogger(__name__)

@dataclass
class CropRecommendation:
    """Data class for crop recommendation"""
    crop_name: str
    variety: str
    suitability_score: float  # 0-100
    expected_yield: str
    growing_season: str
    days_to_maturity: int
    confidence_level: str  # low, medium, high
    reasons: List[str]
    warnings: List[str]
    care_instructions: List[str]

@dataclass
class SoilAnalysis:
    """Soil analysis data structure"""
    ph: float
    nitrogen: float  # %
    phosphorus: float  # %
    potassium: float  # %
    organic_matter: float  # %
    moisture: float  # %
    temperature: float  # °C
    salinity: float  # dS/m
    texture: str  # clay, loam, sand, etc.

@dataclass
class WeatherConditions:
    """Weather conditions data structure"""
    temperature: float  # °C
    humidity: float  # %
    rainfall_annual: float  # mm
    rainfall_seasonal: float  # mm
    sunshine_hours: float  # hours/day
    wind_speed: float  # km/h
    frost_risk: bool

@dataclass
class LocationContext:
    """Location context data structure"""
    latitude: float
    longitude: float
    elevation: int  # meters
    climate_zone: str
    country: str
    state: str
    growing_zone: str

class CropRecommendationService:
    """
    Intelligent crop recommendation service that analyzes soil, weather, and location
    to suggest optimal crops with detailed care instructions
    """
    
    def __init__(self):
        self.crop_database = self._load_crop_database()
        self.recommendation_cache = {}
        
    def recommend_crops(
        self, 
        soil_data: Dict, 
        weather_data: Dict, 
        location_data: Dict,
        preferences: Dict = None
    ) -> List[CropRecommendation]:
        """
        Main method to get crop recommendations based on all available data
        """
        try:
            # Convert input data to structured format
            soil_analysis = self._parse_soil_data(soil_data)
            weather_conditions = self._parse_weather_data(weather_data)
            location_context = self._parse_location_data(location_data)
            
            # Get base recommendations from database
            candidate_crops = self._get_candidate_crops(
                soil_analysis, weather_conditions, location_context
            )
            
            # Score and rank crops
            scored_crops = []
            for crop in candidate_crops:
                score = self._calculate_suitability_score(
                    crop, soil_analysis, weather_conditions, location_context
                )
                
                if score > 30:  # Only include reasonably suitable crops
                    recommendation = self._create_recommendation(
                        crop, score, soil_analysis, weather_conditions, location_context
                    )
                    scored_crops.append(recommendation)
            
            # Sort by suitability score
            scored_crops.sort(key=lambda x: x.suitability_score, reverse=True)
            
            # Apply user preferences if provided
            if preferences:
                scored_crops = self._apply_user_preferences(scored_crops, preferences)
            
            # Limit to top 10 recommendations
            return scored_crops[:10]
            
        except Exception as e:
            logger.error(f"Error generating crop recommendations: {e}")
            return self._get_fallback_recommendations()
    
    def get_seasonal_recommendations(
        self, 
        soil_data: Dict, 
        weather_data: Dict, 
        location_data: Dict
    ) -> Dict[str, List[CropRecommendation]]:
        """
        Get seasonal crop recommendations
        """
        try:
            recommendations = self.recommend_crops(soil_data, weather_data, location_data)
            
            seasonal_recs = {
                'spring': [],
                'summer': [],
                'fall': [],
                'winter': [],
                'year_round': []
            }
            
            for rec in recommendations:
                season = rec.growing_season.lower()
                if season in seasonal_recs:
                    seasonal_recs[season].append(rec)
                else:
                    seasonal_recs['year_round'].append(rec)
            
            return seasonal_recs
            
        except Exception as e:
            logger.error(f"Error generating seasonal recommendations: {e}")
            return {}
    
    def analyze_crop_compatibility(
        self, 
        crop_name: str,
        soil_data: Dict, 
        weather_data: Dict, 
        location_data: Dict
    ) -> Dict:
        """
        Analyze compatibility of a specific crop with given conditions
        """
        try:
            crop_info = self._get_crop_info(crop_name)
            if not crop_info:
                return {'error': f'Crop {crop_name} not found in database'}
            
            soil_analysis = self._parse_soil_data(soil_data)
            weather_conditions = self._parse_weather_data(weather_data)
            location_context = self._parse_location_data(location_data)
            
            compatibility_score = self._calculate_suitability_score(
                crop_info, soil_analysis, weather_conditions, location_context
            )
            
            analysis = {
                'crop_name': crop_name,
                'compatibility_score': compatibility_score,
                'compatibility_level': self._get_compatibility_level(compatibility_score),
                'soil_compatibility': self._analyze_soil_compatibility(crop_info, soil_analysis),
                'weather_compatibility': self._analyze_weather_compatibility(crop_info, weather_conditions),
                'location_compatibility': self._analyze_location_compatibility(crop_info, location_context),
                'improvement_suggestions': self._get_improvement_suggestions(
                    crop_info, soil_analysis, weather_conditions, location_context
                ),
                'risk_factors': self._identify_risk_factors(
                    crop_info, soil_analysis, weather_conditions, location_context
                )
            }
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error analyzing crop compatibility: {e}")
            return {'error': 'Analysis failed'}
    
    def get_companion_planting_suggestions(self, primary_crop: str) -> Dict:
        """
        Get companion planting suggestions for a primary crop
        """
        try:
            companions = {
                'tomatoes': {
                    'beneficial': ['basil', 'parsley', 'chives', 'marigold'],
                    'neutral': ['lettuce', 'spinach', 'carrots'],
                    'avoid': ['fennel', 'corn', 'broccoli'],
                    'benefits': [
                        'Basil improves flavor and repels pests',
                        'Marigold deters nematodes',
                        'Chives repel aphids'
                    ]
                },
                'corn': {
                    'beneficial': ['beans', 'squash', 'peas'],
                    'neutral': ['sunflowers', 'lettuce'],
                    'avoid': ['tomatoes', 'fennel'],
                    'benefits': [
                        'Three Sisters planting (corn, beans, squash)',
                        'Beans fix nitrogen for corn',
                        'Squash provides ground cover'
                    ]
                },
                'beans': {
                    'beneficial': ['corn', 'carrots', 'cabbage'],
                    'neutral': ['lettuce', 'spinach'],
                    'avoid': ['onions', 'garlic', 'fennel'],
                    'benefits': [
                        'Fix nitrogen for other plants',
                        'Corn provides natural trellis',
                        'Carrots benefit from nitrogen'
                    ]
                }
                # Add more crops as needed
            }
            
            crop_key = primary_crop.lower()
            if crop_key in companions:
                return companions[crop_key]
            else:
                return {
                    'beneficial': [],
                    'neutral': [],
                    'avoid': [],
                    'benefits': ['Companion planting data not available for this crop']
                }
                
        except Exception as e:
            logger.error(f"Error getting companion planting suggestions: {e}")
            return {}
    
    def _load_crop_database(self) -> Dict:
        """
        Load crop database with requirements and characteristics
        """
        # In production, this would load from a comprehensive database
        # For now, using a simplified in-memory database
        return {
            'rice': {
                'name': 'Rice',
                'varieties': ['Basmati', 'Jasmine', 'Brown Rice', 'Wild Rice'],
                'soil_requirements': {
                    'ph_range': [5.5, 7.0],
                    'nitrogen_min': 2.0,
                    'phosphorus_min': 0.5,
                    'potassium_min': 1.5,
                    'organic_matter_min': 3.0,
                    'moisture_range': [80, 100],
                    'texture_preference': ['clay', 'clay_loam']
                },
                'weather_requirements': {
                    'temperature_range': [20, 35],
                    'humidity_min': 60,
                    'rainfall_min': 1000,
                    'sunshine_hours_min': 6,
                    'frost_tolerant': False
                },
                'location_requirements': {
                    'elevation_max': 2000,
                    'climate_zones': ['tropical', 'subtropical'],
                    'growing_zones': ['1-11']
                },
                'characteristics': {
                    'days_to_maturity': 120,
                    'yield_potential': 'High',
                    'water_requirement': 'Very High',
                    'labor_requirement': 'High',
                    'market_value': 'High'
                },
                'growing_seasons': ['summer', 'monsoon'],
                'care_instructions': [
                    'Maintain flooded fields during growing season',
                    'Transplant seedlings at 3-4 weeks',
                    'Apply nitrogen in splits',
                    'Control weeds before flowering'
                ],
                'common_issues': ['blast disease', 'brown spot', 'stem borer']
            },
            'wheat': {
                'name': 'Wheat',
                'varieties': ['Hard Red Winter', 'Soft White', 'Durum', 'Spring Wheat'],
                'soil_requirements': {
                    'ph_range': [6.0, 7.5],
                    'nitrogen_min': 1.5,
                    'phosphorus_min': 0.3,
                    'potassium_min': 1.0,
                    'organic_matter_min': 2.0,
                    'moisture_range': [40, 70],
                    'texture_preference': ['loam', 'clay_loam', 'silt_loam']
                },
                'weather_requirements': {
                    'temperature_range': [15, 25],
                    'humidity_min': 40,
                    'rainfall_min': 400,
                    'sunshine_hours_min': 5,
                    'frost_tolerant': True
                },
                'location_requirements': {
                    'elevation_max': 3000,
                    'climate_zones': ['temperate', 'subtropical'],
                    'growing_zones': ['3-8']
                },
                'characteristics': {
                    'days_to_maturity': 150,
                    'yield_potential': 'High',
                    'water_requirement': 'Medium',
                    'labor_requirement': 'Medium',
                    'market_value': 'High'
                },
                'growing_seasons': ['winter', 'spring'],
                'care_instructions': [
                    'Plant in well-prepared seedbed',
                    'Apply phosphorus at planting',
                    'Top-dress nitrogen at tillering',
                    'Monitor for diseases regularly'
                ],
                'common_issues': ['rust diseases', 'aphids', 'lodging']
            },
            'corn': {
                'name': 'Corn (Maize)',
                'varieties': ['Sweet Corn', 'Dent Corn', 'Flint Corn', 'Popcorn'],
                'soil_requirements': {
                    'ph_range': [6.0, 7.0],
                    'nitrogen_min': 2.5,
                    'phosphorus_min': 0.4,
                    'potassium_min': 2.0,
                    'organic_matter_min': 3.0,
                    'moisture_range': [50, 80],
                    'texture_preference': ['loam', 'clay_loam', 'sandy_loam']
                },
                'weather_requirements': {
                    'temperature_range': [18, 30],
                    'humidity_min': 50,
                    'rainfall_min': 500,
                    'sunshine_hours_min': 7,
                    'frost_tolerant': False
                },
                'location_requirements': {
                    'elevation_max': 2500,
                    'climate_zones': ['temperate', 'subtropical', 'tropical'],
                    'growing_zones': ['2-11']
                },
                'characteristics': {
                    'days_to_maturity': 90,
                    'yield_potential': 'Very High',
                    'water_requirement': 'High',
                    'labor_requirement': 'Medium',
                    'market_value': 'High'
                },
                'growing_seasons': ['summer', 'spring'],
                'care_instructions': [
                    'Plant after soil reaches 16°C',
                    'Side-dress nitrogen at knee-high stage',
                    'Ensure adequate water during tasseling',
                    'Monitor for corn borer'
                ],
                'common_issues': ['corn borer', 'armyworm', 'gray leaf spot']
            },
            'tomatoes': {
                'name': 'Tomatoes',
                'varieties': ['Determinate', 'Indeterminate', 'Cherry', 'Roma'],
                'soil_requirements': {
                    'ph_range': [6.0, 7.0],
                    'nitrogen_min': 2.0,
                    'phosphorus_min': 0.5,
                    'potassium_min': 2.5,
                    'organic_matter_min': 4.0,
                    'moisture_range': [60, 80],
                    'texture_preference': ['loam', 'sandy_loam']
                },
                'weather_requirements': {
                    'temperature_range': [18, 26],
                    'humidity_min': 40,
                    'rainfall_min': 300,
                    'sunshine_hours_min': 6,
                    'frost_tolerant': False
                },
                'location_requirements': {
                    'elevation_max': 2000,
                    'climate_zones': ['temperate', 'subtropical'],
                    'growing_zones': ['2-11']
                },
                'characteristics': {
                    'days_to_maturity': 75,
                    'yield_potential': 'High',
                    'water_requirement': 'Medium',
                    'labor_requirement': 'High',
                    'market_value': 'Very High'
                },
                'growing_seasons': ['summer', 'spring'],
                'care_instructions': [
                    'Start seeds indoors 6-8 weeks before transplant',
                    'Provide support stakes or cages',
                    'Mulch around plants to retain moisture',
                    'Regular pruning for indeterminate varieties'
                ],
                'common_issues': ['blight', 'hornworms', 'blossom end rot']
            },
            'potatoes': {
                'name': 'Potatoes',
                'varieties': ['Russet', 'Red', 'Fingerling', 'Sweet Potatoes'],
                'soil_requirements': {
                    'ph_range': [5.0, 6.5],
                    'nitrogen_min': 1.8,
                    'phosphorus_min': 0.4,
                    'potassium_min': 2.0,
                    'organic_matter_min': 3.5,
                    'moisture_range': [50, 70],
                    'texture_preference': ['sandy_loam', 'loam']
                },
                'weather_requirements': {
                    'temperature_range': [15, 22],
                    'humidity_min': 60,
                    'rainfall_min': 400,
                    'sunshine_hours_min': 5,
                    'frost_tolerant': False
                },
                'location_requirements': {
                    'elevation_max': 4000,
                    'climate_zones': ['temperate', 'subtropical'],
                    'growing_zones': ['1-9']
                },
                'characteristics': {
                    'days_to_maturity': 100,
                    'yield_potential': 'High',
                    'water_requirement': 'Medium',
                    'labor_requirement': 'Medium',
                    'market_value': 'High'
                },
                'growing_seasons': ['spring', 'fall'],
                'care_instructions': [
                    'Plant certified seed potatoes',
                    'Hill soil around plants as they grow',
                    'Avoid overwatering to prevent rot',
                    'Harvest before hard frost'
                ],
                'common_issues': ['late blight', 'colorado beetle', 'scab']
            }
            # Add more crops as needed
        }
    
    def _parse_soil_data(self, soil_data: Dict) -> SoilAnalysis:
        """Convert raw soil data to SoilAnalysis object"""
        try:
            return SoilAnalysis(
                ph=float(soil_data.get('soil_ph', 7.0)),
                nitrogen=float(soil_data.get('nitrogen', 2.0)),
                phosphorus=float(soil_data.get('phosphorus', 0.5)),
                potassium=float(soil_data.get('potassium', 1.5)),
                organic_matter=float(soil_data.get('organic_matter', 3.0)),
                moisture=float(soil_data.get('soil_moisture', 60)),
                temperature=float(soil_data.get('soil_temperature', 20)),
                salinity=float(soil_data.get('salinity', 0.5)),
                texture=soil_data.get('soil_type', 'loam').lower()
            )
        except Exception as e:
            logger.error(f"Error parsing soil data: {e}")
            return SoilAnalysis(7.0, 2.0, 0.5, 1.5, 3.0, 60, 20, 0.5, 'loam')
    
    def _parse_weather_data(self, weather_data: Dict) -> WeatherConditions:
        """Convert raw weather data to WeatherConditions object"""
        try:
            return WeatherConditions(
                temperature=float(weather_data.get('temperature', 25)),
                humidity=float(weather_data.get('humidity', 60)),
                rainfall_annual=float(weather_data.get('rainfall_annual', 800)),
                rainfall_seasonal=float(weather_data.get('rainfall_seasonal', 200)),
                sunshine_hours=float(weather_data.get('sunshine_hours', 6)),
                wind_speed=float(weather_data.get('wind_speed', 10)),
                frost_risk=bool(weather_data.get('frost_risk', False))
            )
        except Exception as e:
            logger.error(f"Error parsing weather data: {e}")
            return WeatherConditions(25, 60, 800, 200, 6, 10, False)
    
    def _parse_location_data(self, location_data: Dict) -> LocationContext:
        """Convert raw location data to LocationContext object"""
        try:
            coordinates = location_data.get('coordinates', {})
            address = location_data.get('address', {})
            elevation = location_data.get('elevation_estimate', {})
            
            return LocationContext(
                latitude=float(coordinates.get('latitude', 0)),
                longitude=float(coordinates.get('longitude', 0)),
                elevation=int(elevation.get('meters', 0)),
                climate_zone=location_data.get('climate_zone', 'temperate'),
                country=address.get('country', 'Unknown'),
                state=address.get('state', 'Unknown'),
                growing_zone=self._determine_growing_zone(
                    float(coordinates.get('latitude', 0))
                )
            )
        except Exception as e:
            logger.error(f"Error parsing location data: {e}")
            return LocationContext(0, 0, 0, 'temperate', 'Unknown', 'Unknown', '5')
    
    def _get_candidate_crops(
        self, 
        soil: SoilAnalysis, 
        weather: WeatherConditions, 
        location: LocationContext
    ) -> List[Dict]:
        """Get candidate crops based on basic compatibility"""
        candidates = []
        
        for crop_name, crop_info in self.crop_database.items():
            # Basic climate zone check
            if location.climate_zone in crop_info['location_requirements']['climate_zones']:
                candidates.append(crop_info)
        
        return candidates
    
    def _calculate_suitability_score(
        self, 
        crop: Dict, 
        soil: SoilAnalysis, 
        weather: WeatherConditions, 
        location: LocationContext
    ) -> float:
        """Calculate overall suitability score for a crop (0-100)"""
        scores = []
        
        # Soil compatibility (40% weight)
        soil_score = self._score_soil_compatibility(crop, soil)
        scores.append(('soil', soil_score, 0.4))
        
        # Weather compatibility (35% weight)
        weather_score = self._score_weather_compatibility(crop, weather)
        scores.append(('weather', weather_score, 0.35))
        
        # Location compatibility (25% weight)
        location_score = self._score_location_compatibility(crop, location)
        scores.append(('location', location_score, 0.25))
        
        # Calculate weighted average
        weighted_score = sum(score * weight for _, score, weight in scores)
        
        return min(100, max(0, weighted_score))
    
    def _score_soil_compatibility(self, crop: Dict, soil: SoilAnalysis) -> float:
        """Score soil compatibility (0-100)"""
        req = crop['soil_requirements']
        score = 0
        
        # pH compatibility (25 points)
        ph_min, ph_max = req['ph_range']
        if ph_min <= soil.ph <= ph_max:
            score += 25
        else:
            # Penalty based on distance from optimal range
            distance = min(abs(soil.ph - ph_min), abs(soil.ph - ph_max))
            score += max(0, 25 - (distance * 10))
        
        # Nutrient levels (25 points each for N, P, K)
        nutrients = [
            (soil.nitrogen, req['nitrogen_min']),
            (soil.phosphorus, req['phosphorus_min']),
            (soil.potassium, req['potassium_min'])
        ]
        
        for actual, required in nutrients:
            if actual >= required:
                score += 25
            else:
                # Partial score if close to requirement
                ratio = actual / required if required > 0 else 1
                score += 25 * ratio
        
        # Organic matter (15 points)
        if soil.organic_matter >= req['organic_matter_min']:
            score += 15
        else:
            ratio = soil.organic_matter / req['organic_matter_min']
            score += 15 * ratio
        
        # Moisture (10 points)
        moisture_min, moisture_max = req['moisture_range']
        if moisture_min <= soil.moisture <= moisture_max:
            score += 10
        else:
            distance = min(abs(soil.moisture - moisture_min), abs(soil.moisture - moisture_max))
            score += max(0, 10 - (distance * 0.2))
        
        return min(100, score)
    
    def _score_weather_compatibility(self, crop: Dict, weather: WeatherConditions) -> float:
        """Score weather compatibility (0-100)"""
        req = crop['weather_requirements']
        score = 0
        
        # Temperature compatibility (30 points)
        temp_min, temp_max = req['temperature_range']
        if temp_min <= weather.temperature <= temp_max:
            score += 30
        else:
            distance = min(abs(weather.temperature - temp_min), abs(weather.temperature - temp_max))
            score += max(0, 30 - (distance * 2))
        
        # Rainfall compatibility (25 points)
        if weather.rainfall_annual >= req['rainfall_min']:
            score += 25
        else:
            ratio = weather.rainfall_annual / req['rainfall_min']
            score += 25 * ratio
        
        # Humidity compatibility (20 points)
        if weather.humidity >= req['humidity_min']:
            score += 20
        else:
            ratio = weather.humidity / req['humidity_min']
            score += 20 * ratio
        
        # Sunshine hours (15 points)
        if weather.sunshine_hours >= req['sunshine_hours_min']:
            score += 15
        else:
            ratio = weather.sunshine_hours / req['sunshine_hours_min']
            score += 15 * ratio
        
        # Frost tolerance (10 points)
        if req['frost_tolerant'] or not weather.frost_risk:
            score += 10
        
        return min(100, score)
    
    def _score_location_compatibility(self, crop: Dict, location: LocationContext) -> float:
        """Score location compatibility (0-100)"""
        req = crop['location_requirements']
        score = 0
        
        # Climate zone compatibility (40 points)
        if location.climate_zone in req['climate_zones']:
            score += 40
        
        # Elevation compatibility (30 points)
        if location.elevation <= req['elevation_max']:
            score += 30
        else:
            # Gradual penalty for higher elevations
            excess = location.elevation - req['elevation_max']
            penalty = min(30, excess / 100)  # 1 point penalty per 100m excess
            score += max(0, 30 - penalty)
        
        # Growing zone compatibility (30 points)
        # This is simplified - in production you'd have detailed zone mapping
        score += 30  # Assuming compatible for now
        
        return min(100, score)
    
    def _create_recommendation(
        self, 
        crop: Dict, 
        score: float, 
        soil: SoilAnalysis, 
        weather: WeatherConditions, 
        location: LocationContext
    ) -> CropRecommendation:
        """Create a detailed crop recommendation"""
        
        # Determine best variety
        best_variety = self._select_best_variety(crop, soil, weather, location)
        
        # Generate reasons for recommendation
        reasons = self._generate_recommendation_reasons(crop, score, soil, weather, location)
        
        # Generate warnings
        warnings = self._generate_warnings(crop, soil, weather, location)
        
        # Get care instructions
        care_instructions = crop['care_instructions'].copy()
        care_instructions.extend(
            self._get_location_specific_care(crop, location)
        )
        
        return CropRecommendation(
            crop_name=crop['name'],
            variety=best_variety,
            suitability_score=round(score, 1),
            expected_yield=crop['characteristics']['yield_potential'],
            growing_season=', '.join(crop['growing_seasons']),
            days_to_maturity=crop['characteristics']['days_to_maturity'],
            confidence_level=self._get_confidence_level(score),
            reasons=reasons,
            warnings=warnings,
            care_instructions=care_instructions
        )
    
    def _select_best_variety(
        self, 
        crop: Dict, 
        soil: SoilAnalysis, 
        weather: WeatherConditions, 
        location: LocationContext
    ) -> str:
        """Select the best variety for given conditions"""
        varieties = crop['varieties']
        
        # Simple variety selection logic
        # In production, this would be much more sophisticated
        if location.climate_zone == 'tropical':
            # Prefer heat-tolerant varieties
            return varieties[0] if varieties else 'Standard'
        elif location.climate_zone == 'temperate':
            # Prefer cold-tolerant varieties
            return varieties[-1] if varieties else 'Standard'
        else:
            return varieties[0] if varieties else 'Standard'
    
    def _generate_recommendation_reasons(
        self, 
        crop: Dict, 
        score: float, 
        soil: SoilAnalysis, 
        weather: WeatherConditions, 
        location: LocationContext
    ) -> List[str]:
        """Generate reasons why this crop is recommended"""
        reasons = []
        
        if score > 80:
            reasons.append('Excellent match for your soil and climate conditions')
        elif score > 60:
            reasons.append('Good compatibility with your growing conditions')
        else:
            reasons.append('Moderate suitability with some adjustments needed')
        
        # Soil-specific reasons
        req = crop['soil_requirements']
        if req['ph_range'][0] <= soil.ph <= req['ph_range'][1]:
            reasons.append(f'Soil pH ({soil.ph}) is optimal for this crop')
        
        if soil.nitrogen >= req['nitrogen_min']:
            reasons.append('Adequate nitrogen levels in soil')
        
        # Weather-specific reasons
        weather_req = crop['weather_requirements']
        if weather_req['temperature_range'][0] <= weather.temperature <= weather_req['temperature_range'][1]:
            reasons.append('Temperature conditions are ideal')
        
        if weather.rainfall_annual >= weather_req['rainfall_min']:
            reasons.append('Sufficient rainfall for crop requirements')
        
        # Location-specific reasons
        if location.climate_zone in crop['location_requirements']['climate_zones']:
            reasons.append(f'Well-suited to {location.climate_zone} climate')
        
        return reasons[:3]  # Limit to top 3 reasons
    
    def _generate_warnings(
        self, 
        crop: Dict, 
        soil: SoilAnalysis, 
        weather: WeatherConditions, 
        location: LocationContext
    ) -> List[str]:
        """Generate warnings about potential issues"""
        warnings = []
        
        # Soil warnings
        req = crop['soil_requirements']
        if soil.ph < req['ph_range'][0]:
            warnings.append(f'Soil pH too low ({soil.ph}) - consider liming')
        elif soil.ph > req['ph_range'][1]:
            warnings.append(f'Soil pH too high ({soil.ph}) - consider sulfur amendment')
        
        if soil.nitrogen < req['nitrogen_min']:
            warnings.append('Nitrogen levels below optimal - additional fertilizer needed')
        
        # Weather warnings
        weather_req = crop['weather_requirements']
        if weather.temperature < weather_req['temperature_range'][0]:
            warnings.append('Temperature may be too cool - consider season extension methods')
        elif weather.temperature > weather_req['temperature_range'][1]:
            warnings.append('High temperatures - provide shade and adequate water')
        
        if weather.rainfall_annual < weather_req['rainfall_min']:
            warnings.append('Insufficient rainfall - irrigation will be necessary')
        
        if weather.frost_risk and not weather_req['frost_tolerant']:
            warnings.append('Frost risk - protection measures may be needed')
        
        # Location warnings
        if location.elevation > crop['location_requirements']['elevation_max']:
            warnings.append('High elevation may affect growth - monitor carefully')
        
        return warnings
    
    def _get_location_specific_care(self, crop: Dict, location: LocationContext) -> List[str]:
        """Get location-specific care instructions"""
        care_tips = []
        
        if location.climate_zone == 'tropical':
            care_tips.extend([
                'Monitor for increased pest pressure in humid conditions',
                'Ensure good drainage during rainy season'
            ])
        elif location.climate_zone == 'arid':
            care_tips.extend([
                'Implement efficient irrigation systems',
                'Use mulching to conserve soil moisture'
            ])
        elif location.climate_zone == 'temperate':
            care_tips.extend([
                'Plan planting after last frost date',
                'Prepare for seasonal weather changes'
            ])
        
        if location.elevation > 1500:
            care_tips.append('Account for shorter growing season at high elevation')
        
        return care_tips
    
    def _get_confidence_level(self, score: float) -> str:
        """Get confidence level based on suitability score"""
        if score >= 80:
            return 'high'
        elif score >= 60:
            return 'medium'
        else:
            return 'low'
    
    def _get_compatibility_level(self, score: float) -> str:
        """Get compatibility level description"""
        if score >= 90:
            return 'Excellent'
        elif score >= 70:
            return 'Good'
        elif score >= 50:
            return 'Fair'
        else:
            return 'Poor'
    
    def _analyze_soil_compatibility(self, crop: Dict, soil: SoilAnalysis) -> Dict:
        """Detailed soil compatibility analysis"""
        req = crop['soil_requirements']
        
        return {
            'ph_status': self._get_range_status(soil.ph, req['ph_range']),
            'nitrogen_status': 'adequate' if soil.nitrogen >= req['nitrogen_min'] else 'low',
            'phosphorus_status': 'adequate' if soil.phosphorus >= req['phosphorus_min'] else 'low',
            'potassium_status': 'adequate' if soil.potassium >= req['potassium_min'] else 'low',
            'organic_matter_status': 'adequate' if soil.organic_matter >= req['organic_matter_min'] else 'low',
            'moisture_status': self._get_range_status(soil.moisture, req['moisture_range']),
            'texture_match': soil.texture in req['texture_preference']
        }
    
    def _analyze_weather_compatibility(self, crop: Dict, weather: WeatherConditions) -> Dict:
        """Detailed weather compatibility analysis"""
        req = crop['weather_requirements']
        
        return {
            'temperature_status': self._get_range_status(weather.temperature, req['temperature_range']),
            'humidity_status': 'adequate' if weather.humidity >= req['humidity_min'] else 'low',
            'rainfall_status': 'adequate' if weather.rainfall_annual >= req['rainfall_min'] else 'low',
            'sunshine_status': 'adequate' if weather.sunshine_hours >= req['sunshine_hours_min'] else 'low',
            'frost_compatibility': req['frost_tolerant'] or not weather.frost_risk
        }
    
    def _analyze_location_compatibility(self, crop: Dict, location: LocationContext) -> Dict:
        """Detailed location compatibility analysis"""
        req = crop['location_requirements']
        
        return {
            'climate_zone_match': location.climate_zone in req['climate_zones'],
            'elevation_status': 'suitable' if location.elevation <= req['elevation_max'] else 'too_high',
            'growing_zone_match': True  # Simplified for now
        }
    
    def _get_improvement_suggestions(
        self, 
        crop: Dict, 
        soil: SoilAnalysis, 
        weather: WeatherConditions, 
        location: LocationContext
    ) -> List[str]:
        """Get suggestions for improving growing conditions"""
        suggestions = []
        
        # Soil improvements
        req = crop['soil_requirements']
        if soil.ph < req['ph_range'][0]:
            suggestions.append('Add lime to raise soil pH')
        elif soil.ph > req['ph_range'][1]:
            suggestions.append('Add sulfur or organic matter to lower soil pH')
        
        if soil.nitrogen < req['nitrogen_min']:
            suggestions.append('Apply nitrogen fertilizer or compost')
        
        if soil.phosphorus < req['phosphorus_min']:
            suggestions.append('Add phosphorus fertilizer or bone meal')
        
        if soil.potassium < req['potassium_min']:
            suggestions.append('Apply potassium fertilizer or wood ash')
        
        if soil.organic_matter < req['organic_matter_min']:
            suggestions.append('Incorporate compost or organic matter')
        
        # Weather adaptations
        weather_req = crop['weather_requirements']
        if weather.rainfall_annual < weather_req['rainfall_min']:
            suggestions.append('Install irrigation system')
        
        if weather.temperature > weather_req['temperature_range'][1]:
            suggestions.append('Provide shade cloth or plant earlier')
        
        return suggestions[:5]  # Limit to top 5 suggestions
    
    def _identify_risk_factors(
        self, 
        crop: Dict, 
        soil: SoilAnalysis, 
        weather: WeatherConditions, 
        location: LocationContext
    ) -> List[str]:
        """Identify potential risk factors"""
        risks = []
        
        # Weather risks
        if weather.frost_risk and not crop['weather_requirements']['frost_tolerant']:
            risks.append('Frost damage risk')
        
        if weather.humidity > 80:
            risks.append('High disease pressure due to humidity')
        
        if weather.rainfall_annual > 1500:
            risks.append('Potential waterlogging and root diseases')
        
        # Soil risks
        if soil.salinity > 2.0:
            risks.append('Soil salinity may affect plant growth')
        
        if soil.moisture > 90:
            risks.append('Risk of waterlogged conditions')
        
        # Common crop issues
        risks.extend(crop.get('common_issues', []))
        
        return risks[:5]  # Limit to top 5 risks
    
    def _get_range_status(self, value: float, range_tuple: Tuple[float, float]) -> str:
        """Check if value is within optimal range"""
        min_val, max_val = range_tuple
        if min_val <= value <= max_val:
            return 'optimal'
        elif value < min_val:
            return 'low'
        else:
            return 'high'
    
    def _apply_user_preferences(
        self, 
        recommendations: List[CropRecommendation], 
        preferences: Dict
    ) -> List[CropRecommendation]:
        """Apply user preferences to filter/sort recommendations"""
        filtered = recommendations.copy()
        
        # Filter by preferred crops if specified
        if 'preferred_crops' in preferences:
            preferred = set(preferences['preferred_crops'])
            filtered = [r for r in filtered if r.crop_name.lower() in 
                       {crop.lower() for crop in preferred}]
        
        # Filter by yield preference
        if preferences.get('yield_priority') == 'high':
            filtered = [r for r in filtered if r.expected_yield in ['High', 'Very High']]
        
        # Filter by growing season
        if 'preferred_season' in preferences:
            season = preferences['preferred_season'].lower()
            filtered = [r for r in filtered if season in r.growing_season.lower()]
        
        return filtered
    
    def _get_crop_info(self, crop_name: str) -> Optional[Dict]:
        """Get crop information from database"""
        crop_key = crop_name.lower().replace(' ', '_')
        return self.crop_database.get(crop_key)
    
    def _determine_growing_zone(self, latitude: float) -> str:
        """Determine USDA growing zone from latitude (simplified)"""
        abs_lat = abs(latitude)
        if abs_lat <= 10:
            return '11'
        elif abs_lat <= 20:
            return '10'
        elif abs_lat <= 30:
            return '9'
        elif abs_lat <= 40:
            return '7'
        elif abs_lat <= 50:
            return '5'
        else:
            return '3'
    
    def _get_fallback_recommendations(self) -> List[CropRecommendation]:
        """Get fallback recommendations when analysis fails"""
        return [
            CropRecommendation(
                crop_name="Mixed Vegetables",
                variety="Standard",
                suitability_score=50.0,
                expected_yield="Medium",
                growing_season="Spring, Summer",
                days_to_maturity=90,
                confidence_level="low",
                reasons=["General recommendation due to analysis limitations"],
                warnings=["Detailed analysis unavailable - conduct soil test"],
                care_instructions=["Follow general vegetable growing practices"]
            )
        ]

# Singleton instance
crop_recommendation_service = CropRecommendationService()