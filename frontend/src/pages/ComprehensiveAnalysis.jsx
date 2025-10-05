import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import WeatherDashboard from '../components/WeatherDashboard';
import { 
  MapPin, 
  Thermometer, 
  Droplets, 
  Leaf, 
  TrendingUp, 
  AlertTriangle,
  CheckCircle,
  Clock,
  DollarSign,
  BarChart3,
  Download,
  Share2
} from 'lucide-react';

const ComprehensiveAnalysis = () => {
  const navigate = useNavigate();
  const [analysisData, setAnalysisData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [formData, setFormData] = useState({
    // Soil sensor data
    soil_moisture: 45,
    ambient_temperature: 25,
    soil_temperature: 22,
    humidity: 65,
    light_intensity: 600,
    soil_ph: 6.8,
    nitrogen_level: 25,
    phosphorus_level: 15,
    potassium_level: 35,
    chlorophyll_content: 38,
    electrochemical_signal: 1.2,
    // Location data
    latitude: 40.7128,
    longitude: -74.0060,
    // Field details
    field_size: 1.0,
    crop_preferences: []
  });

  const [currentWeather, setCurrentWeather] = useState(null);
  const [selectedCrop, setSelectedCrop] = useState('');

  const handleInputChange = (field, value) => {
    setFormData(prev => ({
      ...prev,
      [field]: value
    }));
  };

  const handleLocationUpdate = (lat, lon) => {
    setFormData(prev => ({
      ...prev,
      latitude: lat,
      longitude: lon
    }));
  };

  const runComprehensiveAnalysis = async () => {
    try {
      setLoading(true);
      setError(null);

      const requestData = {
        sensor_data: {
          soil_moisture: parseFloat(formData.soil_moisture),
          ambient_temperature: parseFloat(formData.ambient_temperature),
          soil_temperature: parseFloat(formData.soil_temperature),
          humidity: parseFloat(formData.humidity),
          light_intensity: parseFloat(formData.light_intensity),
          soil_ph: parseFloat(formData.soil_ph),
          nitrogen_level: parseFloat(formData.nitrogen_level),
          phosphorus_level: parseFloat(formData.phosphorus_level),
          potassium_level: parseFloat(formData.potassium_level),
          chlorophyll_content: parseFloat(formData.chlorophyll_content),
          electrochemical_signal: parseFloat(formData.electrochemical_signal)
        },
        location: {
          latitude: parseFloat(formData.latitude),
          longitude: parseFloat(formData.longitude)
        },
        field_size: parseFloat(formData.field_size),
        crop_preferences: formData.crop_preferences.length > 0 ? formData.crop_preferences.split(',').map(c => c.trim()) : null
      };

      const response = await axios.post('/api/analysis/comprehensive', requestData);
      setAnalysisData(response.data);
    } catch (err) {
      console.error('Comprehensive analysis error:', err);
      setError(err.response?.data?.detail || 'Failed to run comprehensive analysis');
    } finally {
      setLoading(false);
    }
  };

  const getHealthScoreColor = (score) => {
    if (score >= 80) return 'text-green-600 bg-green-50';
    if (score >= 60) return 'text-yellow-600 bg-yellow-50';
    return 'text-red-600 bg-red-50';
  };

  const getSuitabilityBadge = (score) => {
    if (score >= 80) return { variant: 'default', text: 'Excellent' };
    if (score >= 60) return { variant: 'secondary', text: 'Good' };
    if (score >= 40) return { variant: 'outline', text: 'Fair' };
    return { variant: 'destructive', text: 'Poor' };
  };

  const exportAnalysis = () => {
    if (!analysisData) return;
    
    const exportData = {
      analysis_id: analysisData.analysis_id,
      timestamp: new Date().toISOString(),
      soil_prediction: analysisData.enhanced_soil_prediction,
      location: analysisData.location_details,
      weather: analysisData.current_weather,
      top_crops: analysisData.crop_recommendations?.slice(0, 3),
      fertilizer_summary: {
        total_cost: analysisData.fertilizer_plan?.cost_analysis?.total_cost || 0,
        main_nutrients: analysisData.fertilizer_plan?.nutrient_deficiencies?.slice(0, 3) || []
      },
      dashboard_summary: analysisData.dashboard_summary
    };

    const blob = new Blob([JSON.stringify(exportData, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `soil-analysis-${new Date().toISOString().slice(0, 10)}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="container mx-auto px-4 py-8 space-y-8">
      <div className="text-center space-y-4">
        <h1 className="text-4xl font-bold text-gray-900">Comprehensive Soil & Crop Analysis</h1>
        <p className="text-lg text-muted-foreground max-w-2xl mx-auto">
          Get complete insights by combining soil analysis, weather forecasting, and intelligent crop recommendations
        </p>
      </div>

      {/* Input Form */}
      <Card>
        <CardHeader>
          <CardTitle>Analysis Parameters</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
            {/* Soil Parameters */}
            <div className="space-y-4">
              <h3 className="text-lg font-semibold flex items-center gap-2">
                <Leaf className="h-5 w-5" />
                Soil Data
              </h3>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <Label htmlFor="soil_moisture">Moisture (%)</Label>
                  <Input
                    id="soil_moisture"
                    type="number"
                    value={formData.soil_moisture}
                    onChange={(e) => handleInputChange('soil_moisture', e.target.value)}
                  />
                </div>
                <div>
                  <Label htmlFor="soil_ph">pH</Label>
                  <Input
                    id="soil_ph"
                    type="number"
                    step="0.1"
                    value={formData.soil_ph}
                    onChange={(e) => handleInputChange('soil_ph', e.target.value)}
                  />
                </div>
                <div>
                  <Label htmlFor="nitrogen_level">N Level (%)</Label>
                  <Input
                    id="nitrogen_level"
                    type="number"
                    value={formData.nitrogen_level}
                    onChange={(e) => handleInputChange('nitrogen_level', e.target.value)}
                  />
                </div>
                <div>
                  <Label htmlFor="phosphorus_level">P Level (%)</Label>
                  <Input
                    id="phosphorus_level"
                    type="number"
                    value={formData.phosphorus_level}
                    onChange={(e) => handleInputChange('phosphorus_level', e.target.value)}
                  />
                </div>
                <div>
                  <Label htmlFor="potassium_level">K Level (%)</Label>
                  <Input
                    id="potassium_level"
                    type="number"
                    value={formData.potassium_level}
                    onChange={(e) => handleInputChange('potassium_level', e.target.value)}
                  />
                </div>
                <div>
                  <Label htmlFor="ambient_temperature">Temp (°C)</Label>
                  <Input
                    id="ambient_temperature"
                    type="number"
                    value={formData.ambient_temperature}
                    onChange={(e) => handleInputChange('ambient_temperature', e.target.value)}
                  />
                </div>
              </div>
            </div>

            {/* Location & Field */}
            <div className="space-y-4">
              <h3 className="text-lg font-semibold flex items-center gap-2">
                <MapPin className="h-5 w-5" />
                Location & Field
              </h3>
              <div className="space-y-4">
                <div>
                  <Label htmlFor="latitude">Latitude</Label>
                  <Input
                    id="latitude"
                    type="number"
                    step="0.0001"
                    value={formData.latitude}
                    onChange={(e) => handleInputChange('latitude', e.target.value)}
                  />
                </div>
                <div>
                  <Label htmlFor="longitude">Longitude</Label>
                  <Input
                    id="longitude"
                    type="number"
                    step="0.0001"
                    value={formData.longitude}
                    onChange={(e) => handleInputChange('longitude', e.target.value)}
                  />
                </div>
                <div>
                  <Label htmlFor="field_size">Field Size (hectares)</Label>
                  <Input
                    id="field_size"
                    type="number"
                    step="0.1"
                    value={formData.field_size}
                    onChange={(e) => handleInputChange('field_size', e.target.value)}
                  />
                </div>
              </div>
            </div>

            {/* Preferences */}
            <div className="space-y-4">
              <h3 className="text-lg font-semibold">Preferences</h3>
              <div>
                <Label htmlFor="crop_preferences">Preferred Crops (comma-separated)</Label>
                <Textarea
                  id="crop_preferences"
                  placeholder="e.g., tomatoes, corn, wheat"
                  value={formData.crop_preferences}
                  onChange={(e) => handleInputChange('crop_preferences', e.target.value)}
                />
              </div>
              <Button 
                onClick={runComprehensiveAnalysis}
                disabled={loading}
                className="w-full"
                size="lg"
              >
                {loading ? (
                  <>
                    <Clock className="h-4 w-4 mr-2 animate-spin" />
                    Running Analysis...
                  </>
                ) : (
                  <>
                    <BarChart3 className="h-4 w-4 mr-2" />
                    Run Comprehensive Analysis
                  </>
                )}
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Error Display */}
      {error && (
        <Alert variant="destructive">
          <AlertTriangle className="h-4 w-4" />
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}

      {/* Weather Dashboard */}
      {formData.latitude && formData.longitude && (
        <WeatherDashboard 
          location={{ latitude: formData.latitude, longitude: formData.longitude }}
          onWeatherUpdate={setCurrentWeather}
        />
      )}

      {/* Analysis Results */}
      {analysisData && (
        <div className="space-y-6">
          {/* Dashboard Summary */}
          <Card>
            <CardHeader>
              <div className="flex items-center justify-between">
                <CardTitle className="flex items-center gap-2">
                  <BarChart3 className="h-5 w-5" />
                  Analysis Summary
                </CardTitle>
                <div className="flex gap-2">
                  <Button onClick={exportAnalysis} variant="outline" size="sm">
                    <Download className="h-4 w-4 mr-2" />
                    Export
                  </Button>
                  <Button variant="outline" size="sm">
                    <Share2 className="h-4 w-4 mr-2" />
                    Share
                  </Button>
                </div>
              </div>
            </CardHeader>
            <CardContent>
              <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-4">
                <div className={`p-4 rounded-lg ${getHealthScoreColor(analysisData.dashboard_summary?.soil_health_score || 50)}`}>
                  <div className="text-2xl font-bold">
                    {Math.round(analysisData.dashboard_summary?.soil_health_score || 50)}%
                  </div>
                  <div className="text-sm font-medium">Soil Health Score</div>
                </div>
                <div className="p-4 rounded-lg bg-blue-50 text-blue-600">
                  <div className="text-2xl font-bold">
                    {analysisData.dashboard_summary?.weather_suitability || 0}%
                  </div>
                  <div className="text-sm font-medium">Weather Suitability</div>
                </div>
                <div className="p-4 rounded-lg bg-green-50 text-green-600">
                  <div className="text-2xl font-bold">
                    {analysisData.dashboard_summary?.optimal_crops_count || 0}
                  </div>
                  <div className="text-sm font-medium">Optimal Crops</div>
                </div>
                <div className="p-4 rounded-lg bg-purple-50 text-purple-600">
                  <Badge variant={analysisData.dashboard_summary?.pest_risk_level === 'high' ? 'destructive' : 'outline'}>
                    {analysisData.dashboard_summary?.pest_risk_level || 'low'} risk
                  </Badge>
                  <div className="text-sm font-medium mt-1">Pest Risk Level</div>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Detailed Results Tabs */}
          <Tabs defaultValue="soil" className="w-full">
            <TabsList className="grid w-full grid-cols-4">
              <TabsTrigger value="soil">Soil Analysis</TabsTrigger>
              <TabsTrigger value="crops">Crop Recommendations</TabsTrigger>
              <TabsTrigger value="fertilizer">Fertilizer Plan</TabsTrigger>
              <TabsTrigger value="insights">Agricultural Insights</TabsTrigger>
            </TabsList>

            <TabsContent value="soil" className="space-y-4">
              <Card>
                <CardHeader>
                  <CardTitle>Enhanced Soil Health Prediction</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    <div className="flex items-center gap-4">
                      <div className={`px-4 py-2 rounded-lg font-medium ${getHealthScoreColor(analysisData.enhanced_soil_prediction?.confidence * 100 || 50)}`}>
                        {analysisData.enhanced_soil_prediction?.prediction || 'Unknown'}
                      </div>
                      <div className="text-sm text-muted-foreground">
                        Confidence: {Math.round((analysisData.enhanced_soil_prediction?.confidence || 0.5) * 100)}%
                      </div>
                    </div>
                    
                    {analysisData.enhanced_soil_prediction?.feature_contributions && (
                      <div>
                        <h4 className="font-medium mb-2">Top Contributing Factors:</h4>
                        <div className="space-y-2">
                          {Object.entries(analysisData.enhanced_soil_prediction.feature_contributions)
                            .slice(0, 5)
                            .map(([feature, data], index) => (
                              <div key={feature} className="flex items-center justify-between p-2 bg-gray-50 rounded">
                                <span className="text-sm font-medium">{feature.replace(/_/g, ' ')}</span>
                                <div className="flex items-center gap-2">
                                  <span className="text-sm">{data.value?.toFixed(1)}</span>
                                  <div className="w-20 bg-gray-200 rounded-full h-2">
                                    <div 
                                      className="bg-blue-500 h-2 rounded-full" 
                                      style={{width: `${Math.min(100, (data.contribution_score || 0))}%`}}
                                    />
                                  </div>
                                </div>
                              </div>
                            ))}
                        </div>
                      </div>
                    )}
                  </div>
                </CardContent>
              </Card>
            </TabsContent>

            <TabsContent value="crops" className="space-y-4">
              <div className="grid md:grid-cols-2 gap-4">
                {analysisData.crop_recommendations?.slice(0, 6).map((crop, index) => {
                  const badge = getSuitabilityBadge(crop.suitability_score);
                  return (
                    <Card key={index}>
                      <CardContent className="p-4">
                        <div className="flex items-center justify-between mb-2">
                          <h3 className="font-semibold text-lg">{crop.crop_name}</h3>
                          <Badge variant={badge.variant}>{badge.text}</Badge>
                        </div>
                        <div className="space-y-2 text-sm">
                          <div>Variety: {crop.variety}</div>
                          <div>Season: {crop.growing_season}</div>
                          <div>Days to Maturity: {crop.days_to_maturity}</div>
                          <div>Expected Yield: {crop.expected_yield}</div>
                          <div className="text-xs text-muted-foreground">
                            Score: {Math.round(crop.suitability_score)}/100
                          </div>
                        </div>
                        {crop.reasons && crop.reasons.length > 0 && (
                          <div className="mt-3 pt-3 border-t">
                            <div className="text-xs font-medium mb-1">Why recommended:</div>
                            <ul className="text-xs text-muted-foreground space-y-1">
                              {crop.reasons.slice(0, 2).map((reason, i) => (
                                <li key={i} className="flex items-start gap-1">
                                  <CheckCircle className="h-3 w-3 text-green-500 mt-0.5 flex-shrink-0" />
                                  {reason}
                                </li>
                              ))}
                            </ul>
                          </div>
                        )}
                      </CardContent>
                    </Card>
                  );
                })}
              </div>
            </TabsContent>

            <TabsContent value="fertilizer" className="space-y-4">
              {analysisData.fertilizer_plan && (
                <div className="space-y-4">
                  <Card>
                    <CardHeader>
                      <CardTitle className="flex items-center gap-2">
                        <DollarSign className="h-5 w-5" />
                        Cost Analysis
                      </CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="grid md:grid-cols-3 gap-4">
                        <div className="text-center p-4 bg-blue-50 rounded-lg">
                          <div className="text-2xl font-bold text-blue-600">
                            ${analysisData.fertilizer_plan.cost_analysis?.total_cost?.toFixed(2) || '0.00'}
                          </div>
                          <div className="text-sm text-muted-foreground">Total Cost</div>
                        </div>
                        <div className="text-center p-4 bg-green-50 rounded-lg">
                          <div className="text-2xl font-bold text-green-600">
                            {analysisData.fertilizer_plan.nutrient_deficiencies?.length || 0}
                          </div>
                          <div className="text-sm text-muted-foreground">Deficiencies Found</div>
                        </div>
                        <div className="text-center p-4 bg-purple-50 rounded-lg">
                          <div className="text-2xl font-bold text-purple-600">
                            {analysisData.fertilizer_plan.fertilizer_recommendations?.length || 0}
                          </div>
                          <div className="text-sm text-muted-foreground">Fertilizers Recommended</div>
                        </div>
                      </div>
                    </CardContent>
                  </Card>

                  {analysisData.fertilizer_plan.nutrient_deficiencies && (
                    <Card>
                      <CardHeader>
                        <CardTitle>Nutrient Deficiencies</CardTitle>
                      </CardHeader>
                      <CardContent>
                        <div className="space-y-3">
                          {analysisData.fertilizer_plan.nutrient_deficiencies.slice(0, 5).map((deficiency, index) => (
                            <div key={index} className="flex items-center justify-between p-3 border rounded-lg">
                              <div>
                                <div className="font-medium">{deficiency.nutrient}</div>
                                <div className="text-sm text-muted-foreground">
                                  Current: {deficiency.current_level}% • Target: {deficiency.optimal_level}%
                                </div>
                              </div>
                              <Badge variant={
                                deficiency.severity === 'severe' ? 'destructive' : 
                                deficiency.severity === 'moderate' ? 'secondary' : 'outline'
                              }>
                                {deficiency.severity}
                              </Badge>
                            </div>
                          ))}
                        </div>
                      </CardContent>
                    </Card>
                  )}
                </div>
              )}
            </TabsContent>

            <TabsContent value="insights" className="space-y-4">
              <div className="grid md:grid-cols-2 gap-6">
                {analysisData.weather_analysis && (
                  <Card>
                    <CardHeader>
                      <CardTitle>Weather-Based Insights</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="space-y-4">
                        <div>
                          <h4 className="font-medium mb-2">Growing Conditions</h4>
                          <div className={`p-3 rounded-lg ${getHealthScoreColor(analysisData.weather_analysis.growing_conditions?.score || 50)}`}>
                            {analysisData.weather_analysis.growing_conditions?.status || 'Unknown'}
                          </div>
                        </div>
                        
                        {analysisData.weather_analysis.irrigation_recommendation && (
                          <div>
                            <h4 className="font-medium mb-2">Irrigation Advice</h4>
                            <Badge variant={
                              analysisData.weather_analysis.irrigation_recommendation.urgency === 'high' ? 'destructive' :
                              analysisData.weather_analysis.irrigation_recommendation.urgency === 'medium' ? 'secondary' : 'outline'
                            }>
                              {analysisData.weather_analysis.irrigation_recommendation.action}
                            </Badge>
                            <p className="text-sm text-muted-foreground mt-1">
                              {analysisData.weather_analysis.irrigation_recommendation.details}
                            </p>
                          </div>
                        )}
                      </div>
                    </CardContent>
                  </Card>
                )}

                {analysisData.regional_suggestions && (
                  <Card>
                    <CardHeader>
                      <CardTitle>Regional Recommendations</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="space-y-3">
                        {analysisData.regional_suggestions.suitable_crops?.slice(0, 5).map((crop, index) => (
                          <div key={index} className="flex items-center gap-2">
                            <Leaf className="h-4 w-4 text-green-500" />
                            <span className="text-sm">{crop}</span>
                          </div>
                        ))}
                      </div>
                    </CardContent>
                  </Card>
                )}
              </div>
            </TabsContent>
          </Tabs>
        </div>
      )}
    </div>
  );
};

export default ComprehensiveAnalysis;