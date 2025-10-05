import logging
import asyncio
from typing import Dict, List, Optional, Tuple
from geopy.geocoders import Nominatim
from geopy.distance import geodesic
from geopy.exc import GeocoderTimedOut, GeocoderServiceError
import json
import os
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class LocationService:
    """
    Location service for handling geolocation, geocoding, and location-based data
    """
    
    def __init__(self):
        self.geocoder = Nominatim(user_agent="SoilAnalysisPro/1.0")
        
        # Cache for location data (expires after 24 hours)
        self._location_cache = {}
        self._cache_file = "data/location_cache.json"
        self._load_cache()
        
        # Agricultural regions data (simplified)
        self.agricultural_zones = {
            'tropical': {
                'characteristics': ['High temperature', 'High humidity', 'Monsoon rainfall'],
                'suitable_crops': ['rice', 'sugarcane', 'banana', 'coconut', 'spices'],
                'challenges': ['pest_pressure', 'disease_risk', 'soil_leaching']
            },
            'subtropical': {
                'characteristics': ['Moderate temperature', 'Seasonal rainfall', 'Winter crops possible'],
                'suitable_crops': ['wheat', 'cotton', 'citrus', 'tobacco', 'vegetables'],
                'challenges': ['water_management', 'seasonal_pests']
            },
            'temperate': {
                'characteristics': ['Distinct seasons', 'Moderate rainfall', 'Cold winters'],
                'suitable_crops': ['corn', 'soybeans', 'potatoes', 'apples', 'grains'],
                'challenges': ['frost_protection', 'short_growing_season']
            },
            'arid': {
                'characteristics': ['Low rainfall', 'High temperature variation', 'Limited water'],
                'suitable_crops': ['drought_resistant_grains', 'dates', 'olives', 'cactus'],
                'challenges': ['water_scarcity', 'soil_salinity', 'extreme_temperatures']
            }
        }
    
    async def get_location_details(self, lat: float, lon: float) -> Optional[Dict]:
        """
        Get comprehensive location details including agricultural context
        """
        try:
            # Check cache first
            cache_key = f"{lat:.3f},{lon:.3f}"
            cached_data = self._get_from_cache(cache_key)
            if cached_data:
                return cached_data
            
            # Get basic location info
            location = self.geocoder.reverse((lat, lon), timeout=10)
            
            if not location:
                return self._get_fallback_location(lat, lon)
            
            # Extract address components
            raw_address = location.raw.get('address', {})
            
            location_data = {
                'coordinates': {
                    'latitude': lat,
                    'longitude': lon
                },
                'address': {
                    'full_address': location.address,
                    'country': raw_address.get('country', 'Unknown'),
                    'country_code': raw_address.get('country_code', '').upper(),
                    'state': raw_address.get('state', raw_address.get('province', '')),
                    'district': raw_address.get('district', raw_address.get('county', '')),
                    'city': raw_address.get('city', raw_address.get('town', raw_address.get('village', ''))),
                    'postal_code': raw_address.get('postcode', '')
                },
                'agricultural_context': await self._get_agricultural_context(lat, lon, raw_address),
                'climate_zone': self._determine_climate_zone(lat, lon),
                'timezone_info': self._get_timezone_info(lon),
                'nearest_cities': await self._find_nearest_cities(lat, lon),
                'elevation_estimate': self._estimate_elevation(lat, lon),
                'metadata': {
                    'cached_at': datetime.now().isoformat(),
                    'source': 'nominatim',
                    'accuracy': 'high'
                }
            }
            
            # Cache the result
            self._save_to_cache(cache_key, location_data)
            
            return location_data
            
        except Exception as e:
            logger.error(f"Error getting location details: {e}")
            return self._get_fallback_location(lat, lon)
    
    async def search_locations(self, query: str, limit: int = 10) -> List[Dict]:
        """
        Search for locations by name with agricultural relevance
        """
        try:
            locations = self.geocoder.geocode(
                query, 
                exactly_one=False, 
                limit=limit, 
                timeout=10,
                addressdetails=True
            )
            
            if not locations:
                return []
            
            results = []
            for location in locations:
                raw_address = location.raw.get('address', {})
                
                result = {
                    'display_name': location.address,
                    'coordinates': {
                        'latitude': location.latitude,
                        'longitude': location.longitude
                    },
                    'address_components': {
                        'country': raw_address.get('country', ''),
                        'state': raw_address.get('state', raw_address.get('province', '')),
                        'city': raw_address.get('city', raw_address.get('town', raw_address.get('village', ''))),
                    },
                    'place_type': raw_address.get('type', 'unknown'),
                    'importance': location.raw.get('importance', 0),
                    'agricultural_relevance': await self._assess_agricultural_relevance(
                        location.latitude, location.longitude, raw_address
                    )
                }
                results.append(result)
            
            # Sort by agricultural relevance and importance
            results.sort(
                key=lambda x: (x['agricultural_relevance']['score'], x['importance']), 
                reverse=True
            )
            
            return results
            
        except Exception as e:
            logger.error(f"Error searching locations: {e}")
            return []
    
    async def find_nearby_agricultural_facilities(self, lat: float, lon: float, radius_km: int = 50) -> Dict:
        """
        Find nearby agricultural facilities and resources
        """
        try:
            # This is a simplified implementation
            # In production, you would integrate with specialized APIs or databases
            
            facilities = {
                'seed_suppliers': await self._find_nearby_places(lat, lon, 'seed shop', radius_km),
                'fertilizer_dealers': await self._find_nearby_places(lat, lon, 'fertilizer shop', radius_km),
                'agricultural_markets': await self._find_nearby_places(lat, lon, 'agricultural market', radius_km),
                'veterinary_services': await self._find_nearby_places(lat, lon, 'veterinary', radius_km),
                'equipment_dealers': await self._find_nearby_places(lat, lon, 'farm equipment', radius_km),
                'research_centers': await self._find_nearby_places(lat, lon, 'agricultural research', radius_km),
            }
            
            return facilities
            
        except Exception as e:
            logger.error(f"Error finding agricultural facilities: {e}")
            return {}
    
    def calculate_distance(self, point1: Tuple[float, float], point2: Tuple[float, float]) -> Dict:
        """
        Calculate distance between two geographical points
        """
        try:
            distance = geodesic(point1, point2)
            
            return {
                'distance_km': round(distance.kilometers, 2),
                'distance_miles': round(distance.miles, 2),
                'bearing': self._calculate_bearing(point1, point2)
            }
            
        except Exception as e:
            logger.error(f"Error calculating distance: {e}")
            return {'distance_km': 0, 'distance_miles': 0, 'bearing': 0}
    
    async def get_regional_crop_recommendations(self, lat: float, lon: float) -> Dict:
        """
        Get crop recommendations based on geographical location
        """
        try:
            location_details = await self.get_location_details(lat, lon)
            if not location_details:
                return {}
            
            climate_zone = location_details.get('climate_zone', 'temperate')
            agricultural_context = location_details.get('agricultural_context', {})
            
            zone_data = self.agricultural_zones.get(climate_zone, self.agricultural_zones['temperate'])
            
            recommendations = {
                'primary_crops': zone_data['suitable_crops'][:5],
                'seasonal_recommendations': self._get_seasonal_crop_recommendations(climate_zone, lat),
                'climate_considerations': zone_data['characteristics'],
                'potential_challenges': zone_data['challenges'],
                'soil_management_tips': self._get_soil_management_tips(climate_zone),
                'water_management_advice': self._get_water_management_advice(climate_zone, agricultural_context),
                'location_specific_notes': agricultural_context.get('farming_notes', [])
            }
            
            return recommendations
            
        except Exception as e:
            logger.error(f"Error getting crop recommendations: {e}")
            return {}
    
    async def _get_agricultural_context(self, lat: float, lon: float, address_data: Dict) -> Dict:
        """
        Analyze agricultural context of the location
        """
        context = {
            'farming_suitability': 'moderate',
            'primary_agriculture_type': 'mixed',
            'water_availability': 'moderate',
            'market_accessibility': 'moderate',
            'farming_notes': []
        }
        
        try:
            # Analyze based on location type and coordinates
            country = address_data.get('country', '').lower()
            state = address_data.get('state', '').lower()
            
            # Simple heuristics (in production, use proper agricultural databases)
            if any(term in country for term in ['india', 'china', 'brazil', 'usa', 'australia']):
                context['farming_suitability'] = 'high'
                context['market_accessibility'] = 'high'
            
            # Climate-based assessments
            if -30 <= lat <= 30:  # Tropical/subtropical
                context['water_availability'] = 'high'
                context['farming_notes'].append('Tropical climate - multiple cropping seasons possible')
            elif 30 <= abs(lat) <= 60:  # Temperate
                context['farming_notes'].append('Temperate climate - seasonal farming patterns')
            else:  # Polar regions
                context['farming_suitability'] = 'low'
                context['farming_notes'].append('Extreme climate - limited growing season')
            
            # Coastal vs inland
            if self._is_coastal_location(address_data):
                context['farming_notes'].append('Coastal location - salt-tolerant crops recommended')
                context['water_availability'] = 'high'
            
            return context
            
        except Exception as e:
            logger.error(f"Error analyzing agricultural context: {e}")
            return context
    
    def _determine_climate_zone(self, lat: float, lon: float) -> str:
        """
        Determine climate zone based on coordinates
        """
        abs_lat = abs(lat)
        
        if abs_lat <= 23.5:
            return 'tropical'
        elif abs_lat <= 35:
            return 'subtropical'
        elif abs_lat <= 60:
            return 'temperate'
        else:
            return 'polar'
    
    def _get_timezone_info(self, lon: float) -> Dict:
        """
        Get timezone information based on longitude
        """
        # Simple timezone estimation
        timezone_offset = int(lon / 15)
        timezone_offset = max(-12, min(12, timezone_offset))
        
        return {
            'utc_offset': timezone_offset,
            'timezone_name': f"UTC{timezone_offset:+d}",
            'estimated': True
        }
    
    async def _find_nearest_cities(self, lat: float, lon: float, limit: int = 3) -> List[Dict]:
        """
        Find nearest major cities
        """
        try:
            # This is a simplified implementation
            # In production, you'd use a proper cities database
            cities = []
            
            # Search for nearby cities (simplified approach)
            search_queries = [
                f"{lat:.1f},{lon:.1f}",
                f"city near {lat:.1f},{lon:.1f}"
            ]
            
            for query in search_queries:
                try:
                    locations = self.geocoder.geocode(
                        query, 
                        exactly_one=False, 
                        limit=limit,
                        timeout=5
                    )
                    
                    if locations:
                        for location in locations[:limit]:
                            city_info = {
                                'name': location.address.split(',')[0],
                                'coordinates': {
                                    'latitude': location.latitude,
                                    'longitude': location.longitude
                                },
                                'distance_km': geodesic(
                                    (lat, lon), 
                                    (location.latitude, location.longitude)
                                ).kilometers
                            }
                            cities.append(city_info)
                        break
                        
                except Exception:
                    continue
            
            # Sort by distance and remove duplicates
            seen_cities = set()
            unique_cities = []
            
            for city in sorted(cities, key=lambda x: x['distance_km']):
                city_name = city['name'].lower()
                if city_name not in seen_cities:
                    seen_cities.add(city_name)
                    unique_cities.append(city)
                    if len(unique_cities) >= limit:
                        break
            
            return unique_cities
            
        except Exception as e:
            logger.error(f"Error finding nearest cities: {e}")
            return []
    
    def _estimate_elevation(self, lat: float, lon: float) -> Dict:
        """
        Estimate elevation (simplified - in production use elevation APIs)
        """
        # Very basic elevation estimation based on geographic patterns
        # In production, use proper elevation APIs like USGS or Google Elevation
        
        estimated_elevation = 0
        
        # Simple heuristics
        if 25 <= abs(lat) <= 45:  # Mountain ranges likely
            estimated_elevation = 500
        elif abs(lat) > 60:  # High latitude regions
            estimated_elevation = 200
        
        return {
            'meters': estimated_elevation,
            'feet': int(estimated_elevation * 3.28084),
            'estimated': True,
            'accuracy': 'low'
        }
    
    async def _assess_agricultural_relevance(self, lat: float, lon: float, address_data: Dict) -> Dict:
        """
        Assess how relevant a location is for agriculture
        """
        score = 0
        factors = []
        
        try:
            # Climate zone scoring
            climate_zone = self._determine_climate_zone(lat, lon)
            if climate_zone in ['tropical', 'subtropical', 'temperate']:
                score += 30
                factors.append(f'Favorable {climate_zone} climate')
            
            # Country/region scoring
            country = address_data.get('country', '').lower()
            if any(term in country for term in ['india', 'china', 'usa', 'brazil', 'argentina']):
                score += 25
                factors.append('Major agricultural country')
            
            # Location type scoring
            place_type = address_data.get('type', '')
            if any(term in place_type.lower() for term in ['village', 'town', 'rural']):
                score += 20
                factors.append('Rural/agricultural area')
            
            # Water availability (simplified)
            if self._is_coastal_location(address_data) or 'river' in str(address_data).lower():
                score += 15
                factors.append('Good water access')
            
            # Population density (inverse scoring)
            if any(term in str(address_data).lower() for term in ['city', 'metro', 'urban']):
                score -= 10
                factors.append('Urban area - limited agricultural land')
            
            relevance_level = 'low'
            if score >= 70:
                relevance_level = 'very_high'
            elif score >= 50:
                relevance_level = 'high'
            elif score >= 30:
                relevance_level = 'medium'
            
            return {
                'score': max(0, min(100, score)),
                'level': relevance_level,
                'factors': factors
            }
            
        except Exception as e:
            logger.error(f"Error assessing agricultural relevance: {e}")
            return {'score': 50, 'level': 'medium', 'factors': ['Assessment unavailable']}
    
    async def _find_nearby_places(self, lat: float, lon: float, place_type: str, radius_km: int) -> List[Dict]:
        """
        Find nearby places of specific type (simplified implementation)
        """
        try:
            # This is a very simplified implementation
            # In production, use proper business directory APIs
            
            search_query = f"{place_type} near {lat:.2f},{lon:.2f}"
            locations = self.geocoder.geocode(
                search_query,
                exactly_one=False,
                limit=5,
                timeout=5
            )
            
            results = []
            if locations:
                for location in locations:
                    distance_km = geodesic(
                        (lat, lon),
                        (location.latitude, location.longitude)
                    ).kilometers
                    
                    if distance_km <= radius_km:
                        results.append({
                            'name': location.address.split(',')[0],
                            'address': location.address,
                            'coordinates': {
                                'latitude': location.latitude,
                                'longitude': location.longitude
                            },
                            'distance_km': round(distance_km, 1)
                        })
            
            return results[:5]  # Limit to 5 results
            
        except Exception as e:
            logger.error(f"Error finding nearby {place_type}: {e}")
            return []
    
    def _calculate_bearing(self, point1: Tuple[float, float], point2: Tuple[float, float]) -> int:
        """
        Calculate bearing between two points
        """
        try:
            import math
            
            lat1, lon1 = math.radians(point1[0]), math.radians(point1[1])
            lat2, lon2 = math.radians(point2[0]), math.radians(point2[1])
            
            dlon = lon2 - lon1
            
            y = math.sin(dlon) * math.cos(lat2)
            x = (math.cos(lat1) * math.sin(lat2) - 
                 math.sin(lat1) * math.cos(lat2) * math.cos(dlon))
            
            bearing = math.atan2(y, x)
            bearing = math.degrees(bearing)
            bearing = (bearing + 360) % 360
            
            return int(bearing)
            
        except Exception:
            return 0
    
    def _get_seasonal_crop_recommendations(self, climate_zone: str, lat: float) -> Dict:
        """
        Get seasonal crop recommendations based on climate and hemisphere
        """
        is_northern = lat > 0
        
        base_seasons = {
            'spring': ['lettuce', 'peas', 'carrots', 'spinach'],
            'summer': ['tomatoes', 'corn', 'beans', 'squash'],
            'fall': ['cabbage', 'broccoli', 'onions', 'garlic'],
            'winter': ['wheat', 'barley', 'cover_crops']
        }
        
        if climate_zone == 'tropical':
            return {
                'wet_season': ['rice', 'sugarcane', 'plantain'],
                'dry_season': ['millet', 'sorghum', 'pulses'],
                'year_round': ['coconut', 'banana', 'cassava']
            }
        elif climate_zone == 'subtropical':
            return {
                'warm_season': ['cotton', 'rice', 'vegetables'],
                'cool_season': ['wheat', 'citrus', 'winter_vegetables'],
                'transition': ['legumes', 'cover_crops']
            }
        else:
            # Adjust for hemisphere
            if not is_northern:
                # Flip seasons for southern hemisphere
                return {
                    'spring': base_seasons['fall'],
                    'summer': base_seasons['winter'],
                    'fall': base_seasons['spring'],
                    'winter': base_seasons['summer']
                }
            return base_seasons
    
    def _get_soil_management_tips(self, climate_zone: str) -> List[str]:
        """
        Get soil management tips based on climate zone
        """
        tips_map = {
            'tropical': [
                'Regular organic matter addition to prevent leaching',
                'Proper drainage to avoid waterlogging',
                'Erosion control on slopes',
                'pH management for acidic soils'
            ],
            'subtropical': [
                'Seasonal soil testing',
                'Cover cropping during off-season',
                'Irrigation management',
                'Nutrient cycling optimization'
            ],
            'temperate': [
                'Winter soil protection',
                'Spring soil preparation',
                'Crop rotation for soil health',
                'Organic matter incorporation'
            ],
            'arid': [
                'Water conservation techniques',
                'Salt management in soils',
                'Wind erosion prevention',
                'Drought-resistant soil amendments'
            ]
        }
        
        return tips_map.get(climate_zone, tips_map['temperate'])
    
    def _get_water_management_advice(self, climate_zone: str, agricultural_context: Dict) -> List[str]:
        """
        Get water management advice based on climate and context
        """
        advice = []
        
        water_availability = agricultural_context.get('water_availability', 'moderate')
        
        if climate_zone == 'arid' or water_availability == 'low':
            advice.extend([
                'Implement drip irrigation systems',
                'Use mulching to reduce evaporation',
                'Collect and store rainwater',
                'Choose drought-resistant crop varieties'
            ])
        elif climate_zone == 'tropical' or water_availability == 'high':
            advice.extend([
                'Ensure proper drainage systems',
                'Monitor for waterlogging',
                'Time planting with rainfall patterns',
                'Use excess water for aquaculture'
            ])
        else:
            advice.extend([
                'Implement efficient irrigation scheduling',
                'Monitor soil moisture regularly',
                'Use weather forecasts for irrigation planning',
                'Consider water storage for dry periods'
            ])
        
        return advice
    
    def _is_coastal_location(self, address_data: Dict) -> bool:
        """
        Check if location is coastal
        """
        address_text = str(address_data).lower()
        coastal_indicators = ['coast', 'beach', 'port', 'harbor', 'bay', 'gulf', 'sea']
        return any(indicator in address_text for indicator in coastal_indicators)
    
    def _load_cache(self):
        """Load location cache from file"""
        try:
            if os.path.exists(self._cache_file):
                with open(self._cache_file, 'r') as f:
                    self._location_cache = json.load(f)
        except Exception as e:
            logger.error(f"Error loading location cache: {e}")
            self._location_cache = {}
    
    def _save_cache(self):
        """Save location cache to file"""
        try:
            os.makedirs(os.path.dirname(self._cache_file), exist_ok=True)
            with open(self._cache_file, 'w') as f:
                json.dump(self._location_cache, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving location cache: {e}")
    
    def _get_from_cache(self, cache_key: str) -> Optional[Dict]:
        """Get data from cache if not expired"""
        try:
            cached_entry = self._location_cache.get(cache_key)
            if cached_entry:
                cached_time = datetime.fromisoformat(cached_entry['metadata']['cached_at'])
                if datetime.now() - cached_time < timedelta(hours=24):
                    return cached_entry
                else:
                    # Remove expired entry
                    del self._location_cache[cache_key]
        except Exception as e:
            logger.error(f"Error accessing cache: {e}")
        return None
    
    def _save_to_cache(self, cache_key: str, data: Dict):
        """Save data to cache"""
        try:
            self._location_cache[cache_key] = data
            # Save cache periodically (every 10 entries)
            if len(self._location_cache) % 10 == 0:
                self._save_cache()
        except Exception as e:
            logger.error(f"Error saving to cache: {e}")
    
    def _get_fallback_location(self, lat: float, lon: float) -> Dict:
        """Get fallback location data when geocoding fails"""
        climate_zone = self._determine_climate_zone(lat, lon)
        
        return {
            'coordinates': {'latitude': lat, 'longitude': lon},
            'address': {
                'full_address': f'Location at {lat:.3f}, {lon:.3f}',
                'country': 'Unknown',
                'country_code': 'UN',
                'state': 'Unknown',
                'district': 'Unknown',
                'city': 'Unknown',
                'postal_code': ''
            },
            'agricultural_context': {
                'farming_suitability': 'unknown',
                'primary_agriculture_type': 'unknown',
                'water_availability': 'unknown',
                'market_accessibility': 'unknown',
                'farming_notes': ['Location data unavailable']
            },
            'climate_zone': climate_zone,
            'timezone_info': self._get_timezone_info(lon),
            'nearest_cities': [],
            'elevation_estimate': self._estimate_elevation(lat, lon),
            'metadata': {
                'cached_at': datetime.now().isoformat(),
                'source': 'fallback',
                'accuracy': 'low'
            }
        }

# Singleton instance
location_service = LocationService()