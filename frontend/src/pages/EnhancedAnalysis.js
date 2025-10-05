import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import WeatherDashboard from '../components/WeatherDashboard';
import LocationPicker from '../components/LocationPicker';
import { 
  Beaker, 
  TrendingUp, 
  MapPin, 
  Cloud, 
  Sprout, 
  BarChart3,
  AlertCircle,
  CheckCircle,
  Clock,
  Zap
} from 'lucide-react';

const EnhancedAnalysis = () => {
  const { user } = useAuth();
  const navigate = useNavigate();
  
  const [location, setLocation] = useState(null);
  const [analysisData, setAnalysisData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  
  // Sample sensor data - in real app, this would come from sensors or user input
  const [sensorData, setSensorData] = useState({
    soil_moisture: 45.2,
    ambient_temperature: 24.5,
    soil_temperature: 22.1,
    humidity: 65.8,
    light_intensity: 450,
    soil_ph: 6.8,
    nitrogen_level: 18.3,
    phosphorus_level: 12.7,
    potassium_level: 28.9,
    chlorophyll_content: 35.4,
    electrochemical_signal: 1.2
  });

  useEffect(() => {
    if (!user) {
      navigate('/login');
    }
  }, [user, navigate]);

  const handleLocationSelect = (selectedLocation) => {
    setLocation(selectedLocation);
    setAnalysisData(null); // Clear previous analysis when location changes
  };

  const runComprehensiveAnalysis = async () => {
    if (!location) {
      alert('Please select a location first');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const token = localStorage.getItem('token');
      const response = await fetch(`${process.env.REACT_APP_API_URL}/api/analyze/comprehensive`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          sensor_data: sensorData,
          location: location,
          field_size: 1.0,
          crop_preferences: ['tomatoes', 'corn', 'wheat']
        })
      });

      if (!response.ok) {
        throw new Error('Failed to run comprehensive analysis');
      }

      const data = await response.json();
      setAnalysisData(data);
      
    } catch (err) {
      console.error('Analysis error:', err);
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const getSoilHealthScore = () => {
    if (!analysisData) return 0;
    
    // Calculate a simple soil health score based on various factors
    const confidence = analysisData.basic_analysis?.confidence || 0;
    return Math.round(confidence * 100);
  };

  const getSoilHealthStatus = (score) => {
    if (score >= 80) return { status: 'Excellent', color: 'text-green-600', bgColor: 'bg-green-100' };
    if (score >= 60) return { status: 'Good', color: 'text-green-500', bgColor: 'bg-green-50' };
    if (score >= 40) return { status: 'Fair', color: 'text-yellow-600', bgColor: 'bg-yellow-100' };
    return { status: 'Poor', color: 'text-red-600', bgColor: 'bg-red-100' };
  };

  const healthScore = getSoilHealthScore();
  const healthStatus = getSoilHealthStatus(healthScore);

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="mb-8">
          <div className="flex items-center space-x-3 mb-4">
            <Zap className="text-blue-600" size={32} />
            <h1 className="text-3xl font-bold text-gray-900">Enhanced Soil Analysis</h1>
          </div>
          <p className="text-gray-600">
            Comprehensive analysis combining soil data, weather conditions, and location insights
          </p>
        </div>

        {/* Main Grid Layout */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          
          {/* Left Column - Location & Weather */}
          <div className="lg:col-span-1 space-y-6">
            {/* Location Picker */}
            <LocationPicker 
              onLocationSelect={handleLocationSelect}
              initialLocation={location}
            />
            
            {/* Weather Dashboard */}
            {location && (
              <WeatherDashboard 
                latitude={location.latitude}
                longitude={location.longitude}
              />
            )}
          </div>

          {/* Right Column - Analysis */}
          <div className="lg:col-span-2 space-y-6">
            
            {/* Sensor Data Card */}
            <div className="bg-white rounded-lg shadow-md p-6">
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-xl font-semibold text-gray-800 flex items-center">
                  <Beaker className="mr-2 text-purple-600" size={24} />
                  Current Soil Readings
                </h2>
                <button
                  onClick={runComprehensiveAnalysis}
                  disabled={loading || !location}
                  className="flex items-center space-x-2 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 text-white px-4 py-2 rounded-md transition-colors"
                >
                  {loading ? (
                    <>
                      <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                      <span>Analyzing...</span>
                    </>
                  ) : (
                    <>
                      <BarChart3 size={16} />
                      <span>Run Analysis</span>
                    </>
                  )}
                </button>
              </div>

              {/* Sensor Data Grid */}
              <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
                <div className="bg-blue-50 rounded-lg p-3">
                  <div className="text-sm text-gray-600">Soil Moisture</div>
                  <div className="text-lg font-semibold text-blue-800">{sensorData.soil_moisture}%</div>
                </div>
                <div className="bg-green-50 rounded-lg p-3">
                  <div className="text-sm text-gray-600">pH Level</div>
                  <div className="text-lg font-semibold text-green-800">{sensorData.soil_ph}</div>
                </div>
                <div className="bg-yellow-50 rounded-lg p-3">
                  <div className="text-sm text-gray-600">Temperature</div>
                  <div className="text-lg font-semibold text-yellow-800">{sensorData.ambient_temperature}°C</div>
                </div>
                <div className="bg-purple-50 rounded-lg p-3">
                  <div className="text-sm text-gray-600">Nitrogen</div>
                  <div className="text-lg font-semibold text-purple-800">{sensorData.nitrogen_level}</div>
                </div>
                <div className="bg-red-50 rounded-lg p-3">
                  <div className="text-sm text-gray-600">Phosphorus</div>
                  <div className="text-lg font-semibold text-red-800">{sensorData.phosphorus_level}</div>
                </div>
                <div className="bg-indigo-50 rounded-lg p-3">
                  <div className="text-sm text-gray-600">Potassium</div>
                  <div className="text-lg font-semibold text-indigo-800">{sensorData.potassium_level}</div>
                </div>
              </div>
            </div>

            {/* Analysis Results */}
            {error && (
              <div className="bg-red-50 border border-red-200 rounded-lg p-4">
                <div className="flex items-center space-x-2">
                  <AlertCircle className="text-red-600" size={20} />
                  <span className="text-red-800 font-medium">Analysis Error</span>
                </div>
                <p className="text-red-700 mt-2">{error}</p>
              </div>
            )}

            {analysisData && (
              <>
                {/* Soil Health Score */}
                <div className={`${healthStatus.bgColor} rounded-lg p-6 border border-opacity-20`}>
                  <div className="flex items-center justify-between mb-4">
                    <h2 className="text-xl font-semibold text-gray-800">Soil Health Score</h2>
                    <div className={`${healthStatus.color} text-2xl font-bold`}>
                      {healthScore}%
                    </div>
                  </div>
                  <div className="flex items-center space-x-2 mb-4">
                    <CheckCircle className={healthStatus.color} size={20} />
                    <span className={`${healthStatus.color} font-medium`}>
                      Status: {healthStatus.status}
                    </span>
                  </div>
                  <div className={`${healthStatus.color} text-sm`}>
                    {analysisData.basic_analysis?.prediction}
                  </div>
                </div>

                {/* Crop Recommendations */}
                {analysisData.crop_recommendations && analysisData.crop_recommendations.length > 0 && (
                  <div className="bg-white rounded-lg shadow-md p-6">
                    <h3 className="text-lg font-semibold text-gray-800 mb-4 flex items-center">
                      <Sprout className="mr-2 text-green-600" size={20} />
                      Recommended Crops
                    </h3>
                    <div className="space-y-3">
                      {analysisData.crop_recommendations.slice(0, 3).map((crop, index) => (
                        <div key={index} className="flex items-center justify-between p-3 bg-green-50 rounded-lg border border-green-200">
                          <div>
                            <div className="font-medium text-green-800">{crop.crop_name}</div>
                            <div className="text-sm text-green-600">
                              Variety: {crop.variety} | {crop.days_to_maturity} days to maturity
                            </div>
                          </div>
                          <div className="text-right">
                            <div className="text-lg font-bold text-green-800">
                              {crop.suitability_score}%
                            </div>
                            <div className="text-xs text-green-600">{crop.confidence_level} confidence</div>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* Agricultural Analysis */}
                {analysisData.agricultural_analysis && (
                  <div className="bg-white rounded-lg shadow-md p-6">
                    <h3 className="text-lg font-semibold text-gray-800 mb-4 flex items-center">
                      <TrendingUp className="mr-2 text-blue-600" size={20} />
                      Agricultural Insights
                    </h3>
                    
                    {/* Growing Conditions */}
                    {analysisData.agricultural_analysis.growing_conditions && (
                      <div className="mb-4 p-4 bg-blue-50 rounded-lg border border-blue-200">
                        <h4 className="font-medium text-blue-800 mb-2">Current Growing Conditions</h4>
                        <div className="text-sm text-blue-700">
                          Status: <span className="font-semibold">{analysisData.agricultural_analysis.growing_conditions.status}</span>
                        </div>
                        <div className="text-xs text-blue-600 mt-2">
                          Score: {analysisData.agricultural_analysis.growing_conditions.score}/100
                        </div>
                      </div>
                    )}

                    {/* Irrigation Recommendation */}
                    {analysisData.agricultural_analysis.irrigation_recommendation && (
                      <div className="mb-4 p-4 bg-cyan-50 rounded-lg border border-cyan-200">
                        <h4 className="font-medium text-cyan-800 mb-2">Irrigation Guidance</h4>
                        <div className="text-sm text-cyan-700">
                          Action: <span className="font-semibold">{analysisData.agricultural_analysis.irrigation_recommendation.action.replace('_', ' ')}</span>
                        </div>
                        <div className="text-xs text-cyan-600 mt-1">
                          {analysisData.agricultural_analysis.irrigation_recommendation.details}
                        </div>
                      </div>
                    )}
                  </div>
                )}

                {/* Enhanced Recommendations */}
                {analysisData.recommendations && (
                  <div className="bg-white rounded-lg shadow-md p-6">
                    <h3 className="text-lg font-semibold text-gray-800 mb-4">Smart Recommendations</h3>
                    
                    {/* Immediate Actions */}
                    {analysisData.recommendations.immediate_actions && analysisData.recommendations.immediate_actions.length > 0 && (
                      <div className="mb-4">
                        <h4 className="font-medium text-red-700 mb-2 flex items-center">
                          <Clock className="mr-2" size={16} />
                          Immediate Actions
                        </h4>
                        <ul className="space-y-1">
                          {analysisData.recommendations.immediate_actions.map((action, index) => (
                            <li key={index} className="text-sm text-red-600 flex items-start">
                              <span className="mr-2">•</span>
                              {action}
                            </li>
                          ))}
                        </ul>
                      </div>
                    )}

                    {/* Weather Specific */}
                    {analysisData.recommendations.weather_specific && analysisData.recommendations.weather_specific.length > 0 && (
                      <div className="mb-4">
                        <h4 className="font-medium text-blue-700 mb-2 flex items-center">
                          <Cloud className="mr-2" size={16} />
                          Weather-Based Advice
                        </h4>
                        <ul className="space-y-1">
                          {analysisData.recommendations.weather_specific.map((advice, index) => (
                            <li key={index} className="text-sm text-blue-600 flex items-start">
                              <span className="mr-2">•</span>
                              {advice}
                            </li>
                          ))}
                        </ul>
                      </div>
                    )}

                    {/* Location Specific */}
                    {analysisData.recommendations.location_specific && analysisData.recommendations.location_specific.length > 0 && (
                      <div className="mb-4">
                        <h4 className="font-medium text-green-700 mb-2 flex items-center">
                          <MapPin className="mr-2" size={16} />
                          Location-Based Tips
                        </h4>
                        <ul className="space-y-1">
                          {analysisData.recommendations.location_specific.map((tip, index) => (
                            <li key={index} className="text-sm text-green-600 flex items-start">
                              <span className="mr-2">•</span>
                              {tip}
                            </li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </div>
                )}
              </>
            )}

            {/* Call to Action */}
            {!analysisData && location && (
              <div className="bg-gradient-to-r from-blue-500 to-purple-600 rounded-lg p-6 text-white text-center">
                <h3 className="text-xl font-semibold mb-2">Ready for Comprehensive Analysis?</h3>
                <p className="mb-4">
                  Get detailed insights combining your soil data with real-time weather and location-specific recommendations.
                </p>
                <button
                  onClick={runComprehensiveAnalysis}
                  className="bg-white text-blue-600 px-6 py-2 rounded-md font-medium hover:bg-gray-100 transition-colors"
                >
                  Start Analysis
                </button>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default EnhancedAnalysis;