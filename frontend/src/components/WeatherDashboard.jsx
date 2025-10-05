import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { 
  Thermometer, 
  Droplets, 
  Wind, 
  Sun, 
  CloudRain,
  TrendingUp,
  AlertTriangle,
  Calendar,
  MapPin,
  Activity
} from 'lucide-react';

const WeatherDashboard = ({ location, onWeatherUpdate }) => {
  const [weatherData, setWeatherData] = useState(null);
  const [forecast, setForecast] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (location?.latitude && location?.longitude) {
      fetchWeatherData();
    }
  }, [location]);

  const fetchWeatherData = async () => {
    try {
      setLoading(true);
      setError(null);

      const [currentResponse, forecastResponse, summaryResponse] = await Promise.all([
        axios.get(`/api/weather/current/${location.latitude}/${location.longitude}`),
        axios.get(`/api/weather/forecast/${location.latitude}/${location.longitude}?days=7`),
        axios.get(`/api/dashboard/weather-summary/${location.latitude}/${location.longitude}`)
      ]);

      setWeatherData(summaryResponse.data);
      setForecast(forecastResponse.data.forecast || []);
      
      // Notify parent component
      if (onWeatherUpdate) {
        onWeatherUpdate(currentResponse.data);
      }
    } catch (err) {
      console.error('Error fetching weather data:', err);
      setError('Failed to fetch weather data');
    } finally {
      setLoading(false);
    }
  };

  const getWeatherIcon = (iconCode) => {
    // Map weather icons to appropriate components or return emoji
    const iconMap = {
      '01d': '☀️', '01n': '🌙',
      '02d': '⛅', '02n': '☁️',
      '03d': '☁️', '03n': '☁️',
      '04d': '☁️', '04n': '☁️',
      '09d': '🌧️', '09n': '🌧️',
      '10d': '🌦️', '10n': '🌦️',
      '11d': '⛈️', '11n': '⛈️',
      '13d': '❄️', '13n': '❄️',
      '50d': '🌫️', '50n': '🌫️'
    };
    return iconMap[iconCode] || '🌤️';
  };

  const getRiskBadgeVariant = (risk) => {
    switch (risk?.toLowerCase()) {
      case 'high': return 'destructive';
      case 'medium': return 'secondary';
      case 'low': return 'outline';
      default: return 'outline';
    }
  };

  const getConditionColor = (condition) => {
    switch (condition?.toLowerCase()) {
      case 'good': return 'text-green-600';
      case 'monitor': return 'text-yellow-600';
      case 'poor': return 'text-red-600';
      default: return 'text-gray-600';
    }
  };

  if (loading) {
    return (
      <div className="space-y-4">
        <div className="animate-pulse">
          <Card>
            <CardContent className="p-6">
              <div className="h-6 bg-gray-200 rounded mb-4"></div>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                {[1, 2, 3, 4].map((i) => (
                  <div key={i} className="h-20 bg-gray-200 rounded"></div>
                ))}
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <Alert variant="destructive">
        <AlertTriangle className="h-4 w-4" />
        <AlertDescription>{error}</AlertDescription>
      </Alert>
    );
  }

  if (!weatherData) return null;

  return (
    <div className="space-y-6">
      {/* Current Weather Header */}
      <Card>
        <CardHeader className="pb-3">
          <CardTitle className="flex items-center gap-2">
            <MapPin className="h-5 w-5" />
            {weatherData.location?.name}, {weatherData.location?.country}
          </CardTitle>
          <p className="text-sm text-muted-foreground">
            Current conditions • {new Date().toLocaleString()}
          </p>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div className="text-center">
              <div className="text-4xl mb-2">
                {getWeatherIcon(weatherData.current?.icon)}
              </div>
              <div className="text-2xl font-bold">
                {weatherData.current?.temperature}°C
              </div>
              <div className="text-sm text-muted-foreground">
                {weatherData.current?.condition}
              </div>
            </div>
            
            <div className="space-y-2">
              <div className="flex items-center gap-2">
                <Droplets className="h-4 w-4 text-blue-500" />
                <span className="text-sm">Humidity: {weatherData.current?.humidity}%</span>
              </div>
              <div className="flex items-center gap-2">
                <Wind className="h-4 w-4 text-gray-500" />
                <span className="text-sm">Wind: {weatherData.current?.wind_speed} km/h</span>
              </div>
            </div>
            
            <div className="space-y-2">
              <div className="flex items-center gap-2">
                <CloudRain className="h-4 w-4 text-blue-600" />
                <span className="text-sm">Rain: {weatherData.current?.rainfall}mm</span>
              </div>
              <div className="flex items-center gap-2">
                <Sun className="h-4 w-4 text-yellow-500" />
                <span className="text-sm">UV Index: 5</span>
              </div>
            </div>
            
            <div className="space-y-2">
              <Badge variant="outline">
                {weatherData.location?.timezone}
              </Badge>
              <div className="text-sm text-muted-foreground">
                Next 7 days: {weatherData.forecast_summary?.min_temp_week}° - {weatherData.forecast_summary?.max_temp_week}°
              </div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Weather Tabs */}
      <Tabs defaultValue="agricultural" className="w-full">
        <TabsList className="grid w-full grid-cols-3">
          <TabsTrigger value="agricultural">Agricultural Insights</TabsTrigger>
          <TabsTrigger value="forecast">7-Day Forecast</TabsTrigger>
          <TabsTrigger value="summary">Week Summary</TabsTrigger>
        </TabsList>
        
        <TabsContent value="agricultural" className="space-y-4">
          <div className="grid md:grid-cols-2 gap-4">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Activity className="h-5 w-5 text-green-500" />
                  Growing Conditions
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className={`text-lg font-semibold ${getConditionColor(weatherData.agricultural_insights?.growing_conditions)}`}>
                  {weatherData.agricultural_insights?.growing_conditions}
                </div>
                <div className="mt-4 space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="text-sm">Irrigation Needed:</span>
                    <Badge variant={weatherData.agricultural_insights?.irrigation_needed ? "secondary" : "outline"}>
                      {weatherData.agricultural_insights?.irrigation_needed ? "Yes" : "No"}
                    </Badge>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-sm">Pest Risk:</span>
                    <Badge variant={getRiskBadgeVariant(weatherData.agricultural_insights?.pest_risk)}>
                      {weatherData.agricultural_insights?.pest_risk}
                    </Badge>
                  </div>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <TrendingUp className="h-5 w-5 text-blue-500" />
                  Recommended Activities
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-2">
                  {weatherData.agricultural_insights?.optimal_activities?.length > 0 ? (
                    weatherData.agricultural_insights.optimal_activities.map((activity, index) => (
                      <div key={index} className="flex items-center gap-2">
                        <div className="w-2 h-2 bg-green-500 rounded-full"></div>
                        <span className="text-sm">{activity}</span>
                      </div>
                    ))
                  ) : (
                    <p className="text-sm text-muted-foreground">
                      Indoor activities recommended due to weather conditions
                    </p>
                  )}
                </div>
              </CardContent>
            </Card>
          </div>
        </TabsContent>
        
        <TabsContent value="forecast" className="space-y-4">
          <div className="grid gap-3">
            {forecast.map((day, index) => (
              <Card key={index} className="p-4">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-4">
                    <div className="text-center">
                      <Calendar className="h-4 w-4 mx-auto mb-1" />
                      <div className="text-sm font-medium">
                        {new Date(day.date).toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' })}
                      </div>
                    </div>
                    <div className="text-2xl">
                      {getWeatherIcon('01d')} {/* Use condition to determine icon */}
                    </div>
                    <div>
                      <div className="font-medium">{day.dominant_condition}</div>
                      <div className="text-sm text-muted-foreground">
                        {day.min_temp}° - {day.max_temp}°C
                      </div>
                    </div>
                  </div>
                  <div className="text-right space-y-1">
                    <div className="flex items-center gap-1">
                      <Droplets className="h-3 w-3 text-blue-500" />
                      <span className="text-sm">{day.avg_humidity}%</span>
                    </div>
                    <div className="flex items-center gap-1">
                      <CloudRain className="h-3 w-3 text-blue-600" />
                      <span className="text-sm">{day.total_rainfall}mm</span>
                    </div>
                  </div>
                </div>
              </Card>
            ))}
          </div>
        </TabsContent>
        
        <TabsContent value="summary" className="space-y-4">
          <div className="grid md:grid-cols-3 gap-4">
            <Card>
              <CardContent className="p-4 text-center">
                <Thermometer className="h-8 w-8 mx-auto mb-2 text-red-500" />
                <div className="text-2xl font-bold">
                  {weatherData.forecast_summary?.min_temp_week}° - {weatherData.forecast_summary?.max_temp_week}°
                </div>
                <div className="text-sm text-muted-foreground">
                  Temperature Range
                </div>
              </CardContent>
            </Card>
            
            <Card>
              <CardContent className="p-4 text-center">
                <CloudRain className="h-8 w-8 mx-auto mb-2 text-blue-500" />
                <div className="text-2xl font-bold">
                  {weatherData.forecast_summary?.rain_days}
                </div>
                <div className="text-sm text-muted-foreground">
                  Rainy Days Expected
                </div>
              </CardContent>
            </Card>
            
            <Card>
              <CardContent className="p-4 text-center">
                <Droplets className="h-8 w-8 mx-auto mb-2 text-blue-600" />
                <div className="text-2xl font-bold">
                  {Math.round(weatherData.forecast_summary?.avg_humidity || 0)}%
                </div>
                <div className="text-sm text-muted-foreground">
                  Average Humidity
                </div>
              </CardContent>
            </Card>
          </div>
        </TabsContent>
      </Tabs>
    </div>
  );
};

export default WeatherDashboard;