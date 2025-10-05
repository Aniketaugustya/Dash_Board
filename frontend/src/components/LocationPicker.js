import React, { useState, useEffect } from 'react';
import { MapPin, Search, Target, Globe } from 'lucide-react';

const LocationPicker = ({ onLocationSelect, initialLocation = null, className = '' }) => {
  const [currentLocation, setCurrentLocation] = useState(initialLocation);
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [gettingLocation, setGettingLocation] = useState(false);

  useEffect(() => {
    if (initialLocation) {
      setCurrentLocation(initialLocation);
    }
  }, [initialLocation]);

  const getCurrentLocation = () => {
    if (!navigator.geolocation) {
      alert('Geolocation is not supported by this browser.');
      return;
    }

    setGettingLocation(true);
    
    navigator.geolocation.getCurrentPosition(
      (position) => {
        const location = {
          latitude: position.coords.latitude,
          longitude: position.coords.longitude,
          address: 'Current Location'
        };
        
        setCurrentLocation(location);
        if (onLocationSelect) {
          onLocationSelect(location);
        }
        setGettingLocation(false);
      },
      (error) => {
        console.error('Error getting location:', error);
        alert('Unable to retrieve your location. Please enter it manually.');
        setGettingLocation(false);
      },
      {
        enableHighAccuracy: true,
        timeout: 10000,
        maximumAge: 300000 // 5 minutes
      }
    );
  };

  const searchLocation = async (query) => {
    if (!query.trim() || query.length < 3) {
      setSearchResults([]);
      return;
    }

    setLoading(true);
    
    try {
      const token = localStorage.getItem('token');
      const headers = {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
      };

      // Use a simple geocoding approach - in production you'd use the location service
      // For now, we'll create mock search results based on common locations
      const mockResults = getMockSearchResults(query);
      setSearchResults(mockResults);
      
    } catch (error) {
      console.error('Location search error:', error);
      setSearchResults([]);
    } finally {
      setLoading(false);
    }
  };

  const getMockSearchResults = (query) => {
    const commonLocations = [
      { name: 'New York, NY, USA', latitude: 40.7128, longitude: -74.0060 },
      { name: 'London, UK', latitude: 51.5074, longitude: -0.1278 },
      { name: 'Paris, France', latitude: 48.8566, longitude: 2.3522 },
      { name: 'Tokyo, Japan', latitude: 35.6762, longitude: 139.6503 },
      { name: 'Sydney, Australia', latitude: -33.8688, longitude: 151.2093 },
      { name: 'Delhi, India', latitude: 28.7041, longitude: 77.1025 },
      { name: 'Mumbai, India', latitude: 19.0760, longitude: 72.8777 },
      { name: 'Bangalore, India', latitude: 12.9716, longitude: 77.5946 },
      { name: 'Los Angeles, CA, USA', latitude: 34.0522, longitude: -118.2437 },
      { name: 'Chicago, IL, USA', latitude: 41.8781, longitude: -87.6298 },
      { name: 'Toronto, Canada', latitude: 43.6532, longitude: -79.3832 },
      { name: 'São Paulo, Brazil', latitude: -23.5558, longitude: -46.6396 },
      { name: 'Lagos, Nigeria', latitude: 6.5244, longitude: 3.3792 },
      { name: 'Cairo, Egypt', latitude: 30.0444, longitude: 31.2357 },
      { name: 'Istanbul, Turkey', latitude: 41.0082, longitude: 28.9784 },
    ];

    return commonLocations
      .filter(location => 
        location.name.toLowerCase().includes(query.toLowerCase())
      )
      .slice(0, 5)
      .map(location => ({
        display_name: location.name,
        latitude: location.latitude,
        longitude: location.longitude,
        address: location.name
      }));
  };

  const handleLocationSelect = (location) => {
    const selectedLocation = {
      latitude: location.latitude,
      longitude: location.longitude,
      address: location.display_name || location.address
    };
    
    setCurrentLocation(selectedLocation);
    setSearchResults([]);
    setSearchQuery('');
    
    if (onLocationSelect) {
      onLocationSelect(selectedLocation);
    }
  };

  const handleSearchChange = (e) => {
    const value = e.target.value;
    setSearchQuery(value);
    
    // Debounce search
    setTimeout(() => {
      if (value === e.target.value) {
        searchLocation(value);
      }
    }, 300);
  };

  return (
    <div className={`bg-white rounded-lg shadow-md p-6 ${className}`}>
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold text-gray-800 flex items-center">
          <MapPin className="mr-2 text-green-600" size={20} />
          Location
        </h3>
        <button
          onClick={getCurrentLocation}
          disabled={gettingLocation}
          className="flex items-center space-x-2 bg-blue-600 hover:bg-blue-700 disabled:bg-blue-400 text-white px-3 py-2 rounded-md text-sm transition-colors"
        >
          <Target size={16} />
          <span>{gettingLocation ? 'Getting...' : 'Use Current'}</span>
        </button>
      </div>

      {/* Current Location Display */}
      {currentLocation && (
        <div className="bg-green-50 rounded-lg p-4 mb-4 border border-green-200">
          <div className="flex items-start space-x-3">
            <Globe className="text-green-600 mt-1" size={16} />
            <div>
              <div className="font-medium text-green-800">
                {currentLocation.address || 'Selected Location'}
              </div>
              <div className="text-sm text-green-600">
                {currentLocation.latitude?.toFixed(4)}, {currentLocation.longitude?.toFixed(4)}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Search Input */}
      <div className="relative">
        <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
          <Search className="text-gray-400" size={16} />
        </div>
        <input
          type="text"
          placeholder="Search for a city or location..."
          value={searchQuery}
          onChange={handleSearchChange}
          className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent"
        />
        {loading && (
          <div className="absolute inset-y-0 right-0 pr-3 flex items-center">
            <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-blue-600"></div>
          </div>
        )}
      </div>

      {/* Search Results */}
      {searchResults.length > 0 && (
        <div className="mt-3 border border-gray-200 rounded-md max-h-48 overflow-y-auto">
          {searchResults.map((result, index) => (
            <button
              key={index}
              onClick={() => handleLocationSelect(result)}
              className="w-full text-left px-4 py-3 hover:bg-gray-50 border-b border-gray-100 last:border-b-0 focus:bg-blue-50 focus:outline-none"
            >
              <div className="font-medium text-gray-900">
                {result.display_name}
              </div>
              <div className="text-sm text-gray-500">
                {result.latitude?.toFixed(4)}, {result.longitude?.toFixed(4)}
              </div>
            </button>
          ))}
        </div>
      )}

      {/* Location Instructions */}
      {!currentLocation && (
        <div className="mt-4 text-sm text-gray-600 bg-blue-50 rounded-lg p-3 border border-blue-200">
          <p className="mb-2">📍 To get accurate weather and location-specific recommendations:</p>
          <ul className="list-disc list-inside space-y-1 text-xs">
            <li>Click "Use Current" to auto-detect your location</li>
            <li>Search for your city or farm location</li>
            <li>Location data helps provide better crop and fertilizer recommendations</li>
          </ul>
        </div>
      )}
    </div>
  );
};

export default LocationPicker;