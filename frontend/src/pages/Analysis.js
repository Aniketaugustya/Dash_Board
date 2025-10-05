import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Leaf, Upload, BarChart3, MapPin, Zap, Camera, Thermometer, Droplets, Eye, AlertCircle, CheckCircle, TrendingUp, Activity, Heart } from 'lucide-react';
import { PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, RadialBarChart, RadialBar } from 'recharts';
import { useAuth } from '../contexts/AuthContext';
import { useTheme } from '../contexts/ThemeContext';
import ChatBot from '../chatbot/components/ChatBot';
import ChatBotToggle from '../chatbot/components/ChatBotToggle';

const Analysis = () => {
  const [activeTab, setActiveTab] = useState('sensor');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [isChatBotVisible, setIsChatBotVisible] = useState(false);
  const { axios } = useAuth();
  const { getColor } = useTheme();

  const [sensorData, setSensorData] = useState({
    soil_moisture: 35,
    ambient_temperature: 25,
    soil_temperature: 20,
    humidity: 60,
    light_intensity: 400,
    soil_ph: 6.5,
    nitrogen_level: 20,
    phosphorus_level: 15,
    potassium_level: 25
  });

  const [location, setLocation] = useState({
    latitude: 0,
    longitude: 0,
    address: ''
  });

  const [imageFile, setImageFile] = useState(null);

  // Health calculation functions
  const calculateSoilHealth = (sensorData) => {
    const optimal = {
      soil_moisture: { min: 25, max: 75 },
      ambient_temperature: { min: 18, max: 35 },
      soil_temperature: { min: 15, max: 30 },
      humidity: { min: 40, max: 80 },
      light_intensity: { min: 200, max: 800 },
      soil_ph: { min: 6.0, max: 7.5 },
      nitrogen_level: { min: 15, max: 40 },
      phosphorus_level: { min: 10, max: 25 },
      potassium_level: { min: 20, max: 50 }
    };

    let totalScore = 0;
    const scores = {};
    
    Object.keys(optimal).forEach(key => {
      const value = sensorData[key];
      const range = optimal[key];
      let score = 0;
      
      if (value >= range.min && value <= range.max) {
        score = 100;
      } else if (value < range.min) {
        score = Math.max(0, (value / range.min) * 100);
      } else {
        score = Math.max(0, 100 - ((value - range.max) / range.max) * 50);
      }
      
      scores[key] = Math.round(score);
      totalScore += score;
    });
    
    return {
      overallHealth: Math.round(totalScore / Object.keys(optimal).length),
      individualScores: scores
    };
  };

  const generateChartData = (sensorData, healthScores) => {
    const parameterData = Object.keys(sensorData).map(key => ({
      name: key.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase()),
      value: sensorData[key],
      health: healthScores.individualScores[key] || 0,
      optimal: getOptimalRange(key)
    }));

    const healthDistribution = [
      { name: 'Excellent', value: Object.values(healthScores.individualScores).filter(s => s >= 90).length, fill: '#10b981' },
      { name: 'Good', value: Object.values(healthScores.individualScores).filter(s => s >= 70 && s < 90).length, fill: '#06b6d4' },
      { name: 'Fair', value: Object.values(healthScores.individualScores).filter(s => s >= 50 && s < 70).length, fill: '#f59e0b' },
      { name: 'Poor', value: Object.values(healthScores.individualScores).filter(s => s < 50).length, fill: '#ef4444' }
    ];

    return { parameterData, healthDistribution };
  };

  const getOptimalRange = (parameter) => {
    const ranges = {
      soil_moisture: '25-75%',
      ambient_temperature: '18-35°C',
      soil_temperature: '15-30°C',
      humidity: '40-80%',
      light_intensity: '200-800 lux',
      soil_ph: '6.0-7.5',
      nitrogen_level: '15-40 ppm',
      phosphorus_level: '10-25 ppm',
      potassium_level: '20-50 ppm'
    };
    return ranges[parameter] || 'N/A';
  };

  const handleSensorChange = (e) => {
    setSensorData({
      ...sensorData,
      [e.target.name]: parseFloat(e.target.value)
    });
  };

  const handleLocationChange = (e) => {
    setLocation({
      ...location,
      [e.target.name]: e.target.value
    });
  };

  const handleSensorSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    setResult(null);

    try {
      const response = await axios.post('/api/analyze/sensor', {
        sensor_data: sensorData,
        location: location.latitude && location.longitude ? location : null
      });
      setResult(response.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Analysis failed');
    } finally {
      setLoading(false);
    }
  };

  const handleImageSubmit = async (e) => {
    e.preventDefault();
    if (!imageFile) {
      setError('Please select an image file');
      return;
    }

    setLoading(true);
    setError('');
    setResult(null);

    const formData = new FormData();
    formData.append('file', imageFile);
    if (location.latitude && location.longitude) {
      formData.append('location', JSON.stringify(location));
    }

    try {
      const response = await axios.post('/api/analyze/image', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      setResult(response.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Image analysis failed');
    } finally {
      setLoading(false);
    }
  };

  const sensorFields = [
    { name: 'soil_moisture', label: 'Soil Moisture (%)', min: 0, max: 100, unit: '%' },
    { name: 'ambient_temperature', label: 'Ambient Temperature', min: -10, max: 50, unit: '°C' },
    { name: 'soil_temperature', label: 'Soil Temperature', min: 0, max: 40, unit: '°C' },
    { name: 'humidity', label: 'Humidity', min: 0, max: 100, unit: '%' },
    { name: 'light_intensity', label: 'Light Intensity', min: 0, max: 1000, unit: 'lux' },
    { name: 'soil_ph', label: 'Soil pH', min: 0, max: 14, step: 0.1, unit: '' },
    { name: 'nitrogen_level', label: 'Nitrogen Level', min: 0, max: 50, unit: 'ppm' },
    { name: 'phosphorus_level', label: 'Phosphorus Level', min: 0, max: 30, unit: 'ppm' },
    { name: 'potassium_level', label: 'Potassium Level', min: 0, max: 60, unit: 'ppm' }
  ];

  const containerVariants = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: {
        staggerChildren: 0.1
      }
    }
  };

  const cardVariants = {
    hidden: { y: 20, opacity: 0 },
    visible: {
      y: 0,
      opacity: 1,
      transition: {
        type: "spring",
        stiffness: 100
      }
    }
  };

  return (
    <div className={`min-h-screen ${getColor('bg.accent')} p-4 sm:p-6 lg:p-8 transition-colors duration-300`}>
      {/* Header */}
      <motion.div 
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        className="mb-8"
      >
        <div className="text-center mb-8">
          <motion.div
            initial={{ scale: 0 }}
            animate={{ scale: 1 }}
            transition={{ delay: 0.2, type: "spring" }}
            className="w-16 h-16 bg-gradient-to-r from-green-500 to-blue-500 rounded-2xl flex items-center justify-center mx-auto mb-4 shadow-lg"
          >
            <Leaf className="w-8 h-8 text-white" />
          </motion.div>
          <h1 className="text-3xl sm:text-4xl lg:text-5xl font-bold text-gray-900 mb-3">
            Soil Analysis Studio
          </h1>
          <p className="text-gray-600 max-w-2xl mx-auto">
            Discover the health of your soil with our AI-powered analysis tools. Choose between sensor data or image analysis.
          </p>
        </div>

        {/* Enhanced Tab Navigation */}
        <div className="bg-white rounded-2xl shadow-lg border border-gray-200 p-2 max-w-md mx-auto">
          <div className="flex relative">
            <motion.div
              className="absolute inset-y-1 bg-gradient-to-r from-green-500 to-green-600 rounded-xl shadow-md"
              initial={false}
              animate={{
                x: activeTab === 'sensor' ? 0 : '50%',
                width: '50%'
              }}
              transition={{ type: "spring", stiffness: 300, damping: 30 }}
            />
            <button
              onClick={() => setActiveTab('sensor')}
              className={`relative flex-1 py-4 px-6 text-center font-semibold transition-colors duration-200 rounded-xl ${
                activeTab === 'sensor'
                  ? 'text-white'
                  : 'text-gray-600 hover:text-gray-900'
              }`}
            >
              <BarChart3 className="w-5 h-5 inline-block mr-2" />
              <span className="hidden sm:inline">Sensor Analysis</span>
              <span className="sm:hidden">Sensor</span>
            </button>
            <button
              onClick={() => setActiveTab('image')}
              className={`relative flex-1 py-4 px-6 text-center font-semibold transition-colors duration-200 rounded-xl ${
                activeTab === 'image'
                  ? 'text-white'
                  : 'text-gray-600 hover:text-gray-900'
              }`}
            >
              <Camera className="w-5 h-5 inline-block mr-2" />
              <span className="hidden sm:inline">Image Analysis</span>
              <span className="sm:hidden">Image</span>
            </button>
          </div>
        </div>
      </motion.div>

      {/* Main Content */}
      <motion.div
        variants={containerVariants}
        initial="hidden"
        animate="visible"
        className="grid lg:grid-cols-2 gap-6 lg:gap-8"
      >
        {/* Analysis Form */}
        <motion.div 
          variants={cardVariants}
          className="bg-white rounded-2xl shadow-lg border border-gray-200 p-6 sm:p-8 relative overflow-hidden"
        >
          <div className="absolute top-0 right-0 w-32 h-32 bg-gradient-to-bl from-green-100 to-transparent rounded-full -translate-y-16 translate-x-16"></div>
          <div className="relative">
          <AnimatePresence mode="wait">
            {activeTab === 'sensor' ? (
              <motion.form 
                key="sensor"
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: 20 }}
                onSubmit={handleSensorSubmit} 
                className="space-y-6"
              >
                <div className="flex items-center space-x-3 mb-6">
                  <div className="p-2 bg-blue-100 rounded-lg">
                    <BarChart3 className="w-6 h-6 text-blue-600" />
                  </div>
                  <div>
                    <h3 className="text-xl font-bold text-gray-900">Sensor Data Analysis</h3>
                    <p className="text-gray-600 text-sm">Enter your soil sensor readings</p>
                  </div>
                </div>
                
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  {sensorFields.map((field, index) => {
                    const getFieldIcon = (fieldName) => {
                      if (fieldName.includes('moisture')) return <Droplets className="w-4 h-4" />;
                      if (fieldName.includes('temperature')) return <Thermometer className="w-4 h-4" />;
                      if (fieldName.includes('ph')) return <Eye className="w-4 h-4" />;
                      return <BarChart3 className="w-4 h-4" />;
                    };

                    return (
                      <motion.div 
                        key={field.name}
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: index * 0.05 }}
                        className="group"
                      >
                        <label className="block text-sm font-semibold text-gray-700 mb-2 flex items-center space-x-2">
                          <span className="text-gray-400 group-focus-within:text-blue-500 transition-colors">
                            {getFieldIcon(field.name)}
                          </span>
                          <span>{field.label} {field.unit && `(${field.unit})`}</span>
                        </label>
                        <div className="relative">
                          <input
                            type="number"
                            name={field.name}
                            min={field.min}
                            max={field.max}
                            step={field.step || 1}
                            value={sensorData[field.name]}
                            onChange={handleSensorChange}
                            className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all duration-200 bg-gray-50 hover:bg-white"
                            required
                          />
                          <div className="absolute inset-y-0 right-0 flex items-center pr-3 pointer-events-none">
                            <span className="text-gray-400 text-sm">{field.unit}</span>
                          </div>
                        </div>
                      </motion.div>
                    );
                  })}
                </div>

                {/* Location Section */}
                <div className="border-t border-gray-200 pt-6 mt-6">
                  <div className="flex items-center space-x-2 mb-4">
                    <MapPin className="w-5 h-5 text-gray-400" />
                    <h4 className="text-lg font-semibold text-gray-900">Location (Optional)</h4>
                  </div>
                  <div className="space-y-4">
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">Latitude</label>
                        <input
                          type="number"
                          name="latitude"
                          placeholder="e.g., 40.7128"
                          value={location.latitude}
                          onChange={handleLocationChange}
                          className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-green-500 focus:border-transparent bg-gray-50 hover:bg-white transition-colors"
                          step="any"
                        />
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">Longitude</label>
                        <input
                          type="number"
                          name="longitude"
                          placeholder="e.g., -74.0060"
                          value={location.longitude}
                          onChange={handleLocationChange}
                          className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-green-500 focus:border-transparent bg-gray-50 hover:bg-white transition-colors"
                          step="any"
                        />
                      </div>
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">Address</label>
                      <input
                        type="text"
                        name="address"
                        placeholder="Enter your location address"
                        value={location.address}
                        onChange={handleLocationChange}
                        className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-green-500 focus:border-transparent bg-gray-50 hover:bg-white transition-colors"
                      />
                    </div>
                  </div>
                </div>

                {/* Submit Button */}
                <motion.button
                  type="submit"
                  disabled={loading}
                  className="w-full bg-gradient-to-r from-blue-500 to-blue-600 text-white py-4 px-6 rounded-xl font-semibold shadow-lg hover:shadow-xl transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center space-x-2"
                  whileHover={{ scale: loading ? 1 : 1.02 }}
                  whileTap={{ scale: loading ? 1 : 0.98 }}
                >
                  {loading ? (
                    <>
                      <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                      <span>Analyzing...</span>
                    </>
                  ) : (
                    <>
                      <Zap className="w-5 h-5" />
                      <span>Analyze Sensor Data</span>
                    </>
                  )}
                </motion.button>
              </motion.form>
            ) : (
              <motion.form 
                key="image"
                initial={{ opacity: 0, x: 20 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: -20 }}
                onSubmit={handleImageSubmit} 
                className="space-y-6"
              >
                <div className="flex items-center space-x-3 mb-6">
                  <div className="p-2 bg-purple-100 rounded-lg">
                    <Camera className="w-6 h-6 text-purple-600" />
                  </div>
                  <div>
                    <h3 className="text-xl font-bold text-gray-900">Image Analysis</h3>
                    <p className="text-gray-600 text-sm">Upload a soil image for AI analysis</p>
                  </div>
                </div>
                
                {/* Image Upload Section */}
                <div className="space-y-4">
                  <label className="block text-sm font-semibold text-gray-700 mb-2">
                    Soil Image
                  </label>
                  <div className="border-2 border-dashed border-gray-300 rounded-xl p-6 text-center hover:border-purple-500 transition-colors group cursor-pointer">
                    <input
                      type="file"
                      accept="image/*"
                      onChange={(e) => setImageFile(e.target.files[0])}
                      className="hidden"
                      id="image-upload"
                      required
                    />
                    <label htmlFor="image-upload" className="cursor-pointer">
                      {imageFile ? (
                        <div className="space-y-2">
                          <CheckCircle className="w-12 h-12 text-green-500 mx-auto" />
                          <p className="text-green-600 font-medium">{imageFile.name}</p>
                          <p className="text-gray-500 text-sm">Click to change image</p>
                        </div>
                      ) : (
                        <div className="space-y-2">
                          <Upload className="w-12 h-12 text-gray-400 group-hover:text-purple-500 mx-auto transition-colors" />
                          <p className="text-gray-600 font-medium">Click to upload soil image</p>
                          <p className="text-gray-500 text-sm">Supports JPG, PNG files</p>
                        </div>
                      )}
                    </label>
                  </div>
                </div>

                {/* Location Section */}
                <div className="border-t border-gray-200 pt-6 mt-6">
                  <div className="flex items-center space-x-2 mb-4">
                    <MapPin className="w-5 h-5 text-gray-400" />
                    <h4 className="text-lg font-semibold text-gray-900">Location (Optional)</h4>
                  </div>
                  <div className="space-y-4">
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">Latitude</label>
                        <input
                          type="number"
                          name="latitude"
                          placeholder="e.g., 40.7128"
                          value={location.latitude}
                          onChange={handleLocationChange}
                          className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-transparent bg-gray-50 hover:bg-white transition-colors"
                          step="any"
                        />
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">Longitude</label>
                        <input
                          type="number"
                          name="longitude"
                          placeholder="e.g., -74.0060"
                          value={location.longitude}
                          onChange={handleLocationChange}
                          className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-transparent bg-gray-50 hover:bg-white transition-colors"
                          step="any"
                        />
                      </div>
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">Address</label>
                      <input
                        type="text"
                        name="address"
                        placeholder="Enter your location address"
                        value={location.address}
                        onChange={handleLocationChange}
                        className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-transparent bg-gray-50 hover:bg-white transition-colors"
                      />
                    </div>
                  </div>
                </div>

                {/* Submit Button */}
                <motion.button
                  type="submit"
                  disabled={loading || !imageFile}
                  className="w-full bg-gradient-to-r from-purple-500 to-purple-600 text-white py-4 px-6 rounded-xl font-semibold shadow-lg hover:shadow-xl transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center space-x-2"
                  whileHover={{ scale: loading ? 1 : 1.02 }}
                  whileTap={{ scale: loading ? 1 : 0.98 }}
                >
                  {loading ? (
                    <>
                      <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                      <span>Analyzing...</span>
                    </>
                  ) : (
                    <>
                      <Camera className="w-5 h-5" />
                      <span>Analyze Image</span>
                    </>
                  )}
                </motion.button>
              </motion.form>
            )}
          </AnimatePresence>
          </div>
        </motion.div>

        {/* Enhanced Results Section */}
        <motion.div 
          variants={cardVariants}
          className="bg-white rounded-2xl shadow-lg border border-gray-200 p-6 sm:p-8 relative overflow-hidden"
        >
          <div className="absolute top-0 right-0 w-32 h-32 bg-gradient-to-bl from-blue-100 to-transparent rounded-full -translate-y-16 translate-x-16"></div>
          <div className="relative">
            <div className="flex items-center space-x-3 mb-6">
              <div className="p-2 bg-green-100 rounded-lg">
                <TrendingUp className="w-6 h-6 text-green-600" />
              </div>
              <div>
                <h3 className="text-xl font-bold text-gray-900">Analysis Results</h3>
                <p className="text-gray-600 text-sm">AI-powered soil insights</p>
              </div>
            </div>
            
            <AnimatePresence mode="wait">
              {error && (
                <motion.div
                  initial={{ opacity: 0, scale: 0.95 }}
                  animate={{ opacity: 1, scale: 1 }}
                  exit={{ opacity: 0, scale: 0.95 }}
                  className="bg-red-50 border border-red-200 rounded-xl p-4 mb-6 flex items-start space-x-3"
                >
                  <AlertCircle className="w-5 h-5 text-red-500 mt-0.5 flex-shrink-0" />
                  <div>
                    <h4 className="font-semibold text-red-800 mb-1">Analysis Failed</h4>
                    <p className="text-red-600 text-sm">{error}</p>
                  </div>
                </motion.div>
              )}

              {result ? (
                <motion.div
                  key="results"
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -20 }}
                  className="space-y-4"
                >
                  {/* Prediction Card */}
                  <motion.div
                    initial={{ opacity: 0, x: -20 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: 0.1 }}
                    className="bg-gradient-to-r from-green-50 to-green-100 border border-green-200 rounded-xl p-6 relative overflow-hidden"
                  >
                    <div className="absolute top-0 right-0 w-16 h-16 bg-green-200 rounded-full -translate-y-8 translate-x-8 opacity-30"></div>
                    <div className="relative flex items-center justify-between">
                      <div>
                        <h4 className="font-bold text-green-800 mb-2 flex items-center space-x-2">
                          <CheckCircle className="w-5 h-5" />
                          <span>Soil Health Prediction</span>
                        </h4>
                        <p className="text-2xl font-bold text-green-900">{result.prediction}</p>
                      </div>
                      <div className={`p-3 rounded-xl ${
                        result.prediction === 'Healthy' ? 'bg-green-500' :
                        result.prediction === 'Moderate Stress' ? 'bg-yellow-500' : 'bg-red-500'
                      }`}>
                        <Leaf className="w-6 h-6 text-white" />
                      </div>
                    </div>
                  </motion.div>

                  {/* Confidence Card */}
                  <motion.div
                    initial={{ opacity: 0, x: -20 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: 0.2 }}
                    className="bg-gradient-to-r from-blue-50 to-blue-100 border border-blue-200 rounded-xl p-6 relative overflow-hidden"
                  >
                    <div className="absolute top-0 right-0 w-16 h-16 bg-blue-200 rounded-full -translate-y-8 translate-x-8 opacity-30"></div>
                    <div className="relative">
                      <h4 className="font-bold text-blue-800 mb-2 flex items-center space-x-2">
                        <TrendingUp className="w-5 h-5" />
                        <span>Confidence Score</span>
                      </h4>
                      <div className="flex items-center space-x-4">
                        <p className="text-3xl font-bold text-blue-900">{(result.confidence * 100).toFixed(1)}%</p>
                        <div className="flex-1">
                          <div className="bg-blue-200 rounded-full h-2">
                            <motion.div
                              initial={{ width: 0 }}
                              animate={{ width: `${result.confidence * 100}%` }}
                              transition={{ delay: 0.5, duration: 1 }}
                              className="bg-blue-600 rounded-full h-2"
                            />
                          </div>
                        </div>
                      </div>
                    </div>
                  </motion.div>

                  {/* Enhanced Health Analysis with Charts */}
                  {(() => {
                    const healthData = calculateSoilHealth(sensorData);
                    const chartData = generateChartData(sensorData, healthData);
                    
                    return (
                      <>
                        {/* Overall Health Score */}
                        <motion.div
                          initial={{ opacity: 0, x: -20 }}
                          animate={{ opacity: 1, x: 0 }}
                          transition={{ delay: 0.25 }}
                          className="bg-gradient-to-r from-purple-50 to-pink-100 border border-purple-200 rounded-xl p-6 relative overflow-hidden"
                        >
                          <div className="absolute top-0 right-0 w-16 h-16 bg-purple-200 rounded-full -translate-y-8 translate-x-8 opacity-30"></div>
                          <div className="relative">
                            <h4 className="font-bold text-purple-800 mb-4 flex items-center space-x-2">
                              <Heart className="w-5 h-5" />
                              <span>Soil Health Score</span>
                            </h4>
                            <div className="flex items-center justify-between">
                              <div className="flex-1">
                                <div className="flex items-center space-x-4">
                                  <div className="text-4xl font-bold text-purple-900">
                                    {healthData.overallHealth}%
                                  </div>
                                  <div className="flex-1 max-w-xs">
                                    <div className="bg-purple-200 rounded-full h-3">
                                      <motion.div
                                        initial={{ width: 0 }}
                                        animate={{ width: `${healthData.overallHealth}%` }}
                                        transition={{ delay: 0.7, duration: 1.5 }}
                                        className={`rounded-full h-3 ${
                                          healthData.overallHealth >= 80 ? 'bg-green-500' :
                                          healthData.overallHealth >= 60 ? 'bg-yellow-500' : 'bg-red-500'
                                        }`}
                                      />
                                    </div>
                                    <p className="text-sm text-purple-700 mt-1">
                                      {healthData.overallHealth >= 80 ? 'Excellent' :
                                       healthData.overallHealth >= 60 ? 'Good' :
                                       healthData.overallHealth >= 40 ? 'Fair' : 'Poor'} Health
                                    </p>
                                  </div>
                                </div>
                              </div>
                              <div className="w-24 h-24">
                                <ResponsiveContainer width="100%" height="100%">
                                  <RadialBarChart cx="50%" cy="50%" innerRadius="60%" outerRadius="90%" data={[{value: healthData.overallHealth, fill: healthData.overallHealth >= 80 ? '#10b981' : healthData.overallHealth >= 60 ? '#f59e0b' : '#ef4444'}]}>
                                    <RadialBar dataKey="value" cornerRadius={10} fill="currentColor" />
                                  </RadialBarChart>
                                </ResponsiveContainer>
                              </div>
                            </div>
                          </div>
                        </motion.div>

                        {/* Parameter Health Chart */}
                        <motion.div
                          initial={{ opacity: 0, x: -20 }}
                          animate={{ opacity: 1, x: 0 }}
                          transition={{ delay: 0.3 }}
                          className="bg-gradient-to-r from-indigo-50 to-cyan-100 border border-indigo-200 rounded-xl p-6"
                        >
                          <h4 className="font-bold text-indigo-800 mb-4 flex items-center space-x-2">
                            <Activity className="w-5 h-5" />
                            <span>Parameter Health Analysis</span>
                          </h4>
                          <div className="h-80">
                            <ResponsiveContainer width="100%" height="100%">
                              <BarChart data={chartData.parameterData} margin={{ top: 20, right: 30, left: 20, bottom: 5 }}>
                                <CartesianGrid strokeDasharray="3 3" className="opacity-30" />
                                <XAxis 
                                  dataKey="name" 
                                  angle={-45}
                                  textAnchor="end"
                                  height={80}
                                  fontSize={12}
                                />
                                <YAxis fontSize={12} />
                                <Tooltip 
                                  contentStyle={{ 
                                    backgroundColor: 'rgba(255, 255, 255, 0.95)', 
                                    border: '1px solid #e5e7eb',
                                    borderRadius: '8px',
                                    boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)'
                                  }}
                                  formatter={(value, name) => [
                                    name === 'health' ? `${value}%` : value,
                                    name === 'health' ? 'Health Score' : 'Current Value'
                                  ]}
                                  labelFormatter={(label) => `Parameter: ${label}`}
                                />
                                <Legend />
                                <Bar dataKey="health" fill="#3b82f6" name="Health Score (%)" radius={[4, 4, 0, 0]} />
                              </BarChart>
                            </ResponsiveContainer>
                          </div>
                        </motion.div>

                        {/* Health Distribution Pie Chart */}
                        <motion.div
                          initial={{ opacity: 0, x: -20 }}
                          animate={{ opacity: 1, x: 0 }}
                          transition={{ delay: 0.35 }}
                          className="bg-gradient-to-r from-emerald-50 to-teal-100 border border-emerald-200 rounded-xl p-6"
                        >
                          <h4 className="font-bold text-emerald-800 mb-4 flex items-center space-x-2">
                            <BarChart3 className="w-5 h-5" />
                            <span>Health Distribution</span>
                          </h4>
                          <div className="flex items-center justify-between">
                            <div className="h-64 flex-1">
                              <ResponsiveContainer width="100%" height="100%">
                                <PieChart>
                                  <Pie
                                    data={chartData.healthDistribution}
                                    cx="50%"
                                    cy="50%"
                                    innerRadius={40}
                                    outerRadius={80}
                                    paddingAngle={5}
                                    dataKey="value"
                                  >
                                    {chartData.healthDistribution.map((entry, index) => (
                                      <Cell key={`cell-${index}`} fill={entry.fill} />
                                    ))}
                                  </Pie>
                                  <Tooltip 
                                    contentStyle={{ 
                                      backgroundColor: 'rgba(255, 255, 255, 0.95)', 
                                      border: '1px solid #e5e7eb',
                                      borderRadius: '8px',
                                      boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)'
                                    }}
                                  />
                                  <Legend />
                                </PieChart>
                              </ResponsiveContainer>
                            </div>
                            <div className="ml-6 space-y-2">
                              {chartData.healthDistribution.map((item, index) => (
                                <div key={index} className="flex items-center space-x-2">
                                  <div className="w-3 h-3 rounded-full" style={{ backgroundColor: item.fill }}></div>
                                  <span className="text-sm font-medium text-gray-700">
                                    {item.name}: {item.value} parameters
                                  </span>
                                </div>
                              ))}
                            </div>
                          </div>
                        </motion.div>
                      </>
                    );
                  })()}

                  {/* Detailed Analysis */}
                  {result.detailed_analysis && (
                    <motion.div
                      initial={{ opacity: 0, x: -20 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ delay: 0.3 }}
                      className="bg-gray-50 border border-gray-200 rounded-xl p-6"
                    >
                      <h4 className="font-bold text-gray-800 mb-3 flex items-center space-x-2">
                        <Eye className="w-5 h-5" />
                        <span>Detailed Analysis</span>
                      </h4>
                      <p className="text-gray-700 leading-relaxed">{result.detailed_analysis}</p>
                    </motion.div>
                  )}

                  {/* Recommendations */}
                  {result.recommendations && (
                    <motion.div
                      initial={{ opacity: 0, x: -20 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ delay: 0.4 }}
                      className="bg-gradient-to-r from-amber-50 to-orange-100 border border-amber-200 rounded-xl p-6"
                    >
                      <h4 className="font-bold text-amber-800 mb-4 flex items-center space-x-2">
                        <Zap className="w-5 h-5" />
                        <span>Recommended Actions</span>
                      </h4>
                      <div className="space-y-3">
                        {result.recommendations.map((rec, index) => (
                          <motion.div
                            key={index}
                            initial={{ opacity: 0, x: -10 }}
                            animate={{ opacity: 1, x: 0 }}
                            transition={{ delay: 0.5 + index * 0.1 }}
                            className="flex items-start space-x-3 bg-white bg-opacity-50 rounded-lg p-3"
                          >
                            <div className="w-6 h-6 bg-amber-500 rounded-full flex items-center justify-center flex-shrink-0 mt-0.5">
                              <span className="text-white text-xs font-bold">{index + 1}</span>
                            </div>
                            <p className="text-amber-800 leading-relaxed">{rec}</p>
                          </motion.div>
                        ))}
                      </div>
                    </motion.div>
                  )}
                </motion.div>
              ) : (
                <motion.div
                  key="empty"
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  exit={{ opacity: 0 }}
                  className="text-center py-12"
                >
                  <motion.div
                    animate={{
                      y: [0, -10, 0]
                    }}
                    transition={{
                      duration: 2,
                      repeat: Infinity,
                      ease: "easeInOut"
                    }}
                    className="w-20 h-20 bg-gradient-to-r from-green-400 to-blue-500 rounded-2xl flex items-center justify-center mx-auto mb-6 shadow-lg"
                  >
                    <Leaf className="w-10 h-10 text-white" />
                  </motion.div>
                  <h4 className="text-lg font-semibold text-gray-800 mb-2">Ready for Analysis</h4>
                  <p className="text-gray-600">Fill out the form and run an analysis to see detailed results here</p>
                </motion.div>
              )}
            </AnimatePresence>
          </div>
        </motion.div>
      </motion.div>
      
      {/* Chatbot Integration */}
      {!isChatBotVisible && (
        <ChatBotToggle 
          onClick={() => setIsChatBotVisible(true)}
          hasNotification={result ? true : false}
        />
      )}
      
      <ChatBot 
        isVisible={isChatBotVisible}
        onToggle={() => setIsChatBotVisible(false)}
        soilData={sensorData}
      />
    </div>
  );
};

export default Analysis;
