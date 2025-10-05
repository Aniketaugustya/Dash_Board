import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';

class ChatService {
  constructor() {
    this.apiClient = axios.create({
      baseURL: API_BASE_URL,
      headers: {
        'Content-Type': 'application/json'
      }
    });
  }

  // Set authentication token
  setAuthToken(token) {
    if (token) {
      this.apiClient.defaults.headers.common['Authorization'] = `Bearer ${token}`;
    } else {
      delete this.apiClient.defaults.headers.common['Authorization'];
    }
  }

  // Get soil analysis
  async getSoilAnalysis(soilData) {
    try {
      const response = await this.apiClient.post('/soil/analyze', soilData);
      return response.data;
    } catch (error) {
      console.error('Error getting soil analysis:', error);
      throw error;
    }
  }

  // Get crop recommendations
  async getCropRecommendations(analysisData) {
    try {
      const response = await this.apiClient.post('/recommendations/crops', analysisData);
      return response.data;
    } catch (error) {
      console.error('Error getting crop recommendations:', error);
      throw error;
    }
  }

  // Get weather data
  async getWeatherData(lat, lon) {
    try {
      const response = await this.apiClient.get(`/weather/current/${lat}/${lon}`);
      return response.data;
    } catch (error) {
      console.error('Error getting weather data:', error);
      throw error;
    }
  }

  // Get comprehensive analysis
  async getComprehensiveAnalysis(requestData) {
    try {
      const response = await this.apiClient.post('/analysis/comprehensive', requestData);
      return response.data;
    } catch (error) {
      console.error('Error getting comprehensive analysis:', error);
      throw error;
    }
  }
}

export const chatService = new ChatService();
export default ChatService;