import React, { useState, useEffect, useRef, useCallback } from 'react';
import { motion } from 'framer-motion';
import { Send, X, ThumbsUp, ThumbsDown, Bot, Minimize2, Maximize2 } from 'lucide-react';
import { useTheme } from '../../contexts/ThemeContext';
import { detectLanguage, getLocalizedResponse } from '../utils/languageUtils';
import knowledgeBase from '../data/knowledgeBase';

const ChatBot = ({ isVisible, onToggle, soilData = null }) => {
  const [messages, setMessages] = useState([]);
  const [inputText, setInputText] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const [isMinimized, setIsMinimized] = useState(false);
  const [currentLanguage, setCurrentLanguage] = useState('english');
  const messagesEndRef = useRef(null);
  const { getColor } = useTheme();

  // Initialize chatbot and load knowledge base
  const initializeChatbot = useCallback(() => {
    const welcomeMessage = {
      id: Date.now(),
      type: 'bot',
      text: getLocalizedResponse('greeting', currentLanguage),
      timestamp: new Date(),
      language: currentLanguage
    };
    setMessages([welcomeMessage]);
  }, [currentLanguage]);

  useEffect(() => {
    initializeChatbot();
    knowledgeBase.updateKnowledge(); // Auto-update knowledge base
  }, [initializeChatbot]);

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    scrollToBottom();
  }, [messages]);


  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const handleSendMessage = async () => {
    if (!inputText.trim()) return;

    // Detect language of input
    const detectedLanguage = detectLanguage(inputText);
    if (detectedLanguage !== 'unknown') {
      setCurrentLanguage(detectedLanguage);
    }

    // Add user message
    const userMessage = {
      id: Date.now(),
      type: 'user',
      text: inputText,
      timestamp: new Date(),
      language: detectedLanguage
    };

    setMessages(prev => [...prev, userMessage]);
    setInputText('');
    setIsTyping(true);

    // Simulate thinking delay
    setTimeout(async () => {
      const response = await generateResponse(inputText, detectedLanguage);
      
      const botMessage = {
        id: Date.now() + 1,
        type: 'bot',
        text: response.text,
        timestamp: new Date(),
        language: detectedLanguage,
        confidence: response.confidence,
        suggestions: response.suggestions || []
      };

      setMessages(prev => [...prev, botMessage]);
      setIsTyping(false);
    }, 1000 + Math.random() * 1000);
  };

  const generateResponse = async (query, language) => {
    try {
      // First check if query is related to current soil analysis data
      if (soilData && isQueryAboutCurrentSoil(query)) {
        return generateSoilDataResponse(query, language, soilData);
      }

      // Use knowledge base for general queries
      const kbResponse = knowledgeBase.findResponse(query, language);
      
      if (kbResponse.confidence > 0) {
        return {
          text: kbResponse.response,
          confidence: kbResponse.confidence,
          suggestions: generateSuggestions(kbResponse.category, language)
        };
      }

      // Fallback response
      return {
        text: knowledgeBase.getFallbackResponse(language),
        confidence: 0,
        suggestions: getDefaultSuggestions(language)
      };
    } catch (error) {
      console.error('Error generating response:', error);
      return {
        text: getErrorResponse(language),
        confidence: 0
      };
    }
  };

  const isQueryAboutCurrentSoil = (query) => {
    const currentSoilKeywords = ['current', 'my', 'this', 'meri', 'ye', 'यह', 'मेरी', 'result', 'analysis'];
    return currentSoilKeywords.some(keyword => 
      query.toLowerCase().includes(keyword)
    );
  };

  const generateSoilDataResponse = (query, language, data) => {
    if (!data) return { text: getLocalizedResponse('notUnderstood', language), confidence: 0 };

    const healthData = calculateSoilHealthFromData(data);
    
    const responses = {
      english: `Based on your current soil analysis:
      
🌱 **Soil Health Score**: ${healthData.overallHealth}%
📊 **pH Level**: ${data.soil_ph} (${getPhStatus(data.soil_ph, 'english')})
💧 **Moisture**: ${data.soil_moisture}% (${getMoistureStatus(data.soil_moisture, 'english')})
🌡️ **Temperature**: ${data.soil_temperature}°C
      
${generateHealthRecommendation(healthData, 'english')}`,
      
      hindi: `आपके वर्तमान मिट्टी विश्लेषण के आधार पर:
      
🌱 **मिट्टी स्वास्थ्य स्कोर**: ${healthData.overallHealth}%
📊 **पीएच स्तर**: ${data.soil_ph} (${getPhStatus(data.soil_ph, 'hindi')})
💧 **नमी**: ${data.soil_moisture}% (${getMoistureStatus(data.soil_moisture, 'hindi')})
🌡️ **तापमान**: ${data.soil_temperature}°C
      
${generateHealthRecommendation(healthData, 'hindi')}`,
      
      hinglish: `Aapke current soil analysis ke basis par:
      
🌱 **Soil Health Score**: ${healthData.overallHealth}%
📊 **pH Level**: ${data.soil_ph} (${getPhStatus(data.soil_ph, 'hinglish')})
💧 **Moisture**: ${data.soil_moisture}% (${getMoistureStatus(data.soil_moisture, 'hinglish')})
🌡️ **Temperature**: ${data.soil_temperature}°C
      
${generateHealthRecommendation(healthData, 'hinglish')}`
    };

    return {
      text: responses[language] || responses.english,
      confidence: 0.9
    };
  };

  const calculateSoilHealthFromData = (data) => {
    // Simplified health calculation based on optimal ranges
    const scores = [];
    
    // pH score (optimal: 6.0-7.5)
    const ph = data.soil_ph;
    let phScore = 100;
    if (ph < 6.0 || ph > 7.5) {
      phScore = Math.max(0, 100 - Math.abs(ph - 6.75) * 20);
    }
    scores.push(phScore);

    // Moisture score (optimal: 25-75%)
    const moisture = data.soil_moisture;
    let moistureScore = 100;
    if (moisture < 25 || moisture > 75) {
      moistureScore = moisture < 25 ? (moisture / 25) * 100 : Math.max(0, 100 - ((moisture - 75) / 25) * 100);
    }
    scores.push(moistureScore);

    // Temperature score (optimal: 15-30°C)
    const temp = data.soil_temperature;
    let tempScore = 100;
    if (temp < 15 || temp > 30) {
      tempScore = temp < 15 ? (temp / 15) * 100 : Math.max(0, 100 - ((temp - 30) / 15) * 100);
    }
    scores.push(tempScore);

    const overallHealth = Math.round(scores.reduce((a, b) => a + b, 0) / scores.length);
    return { overallHealth, scores };
  };

  const getPhStatus = (ph, language) => {
    const status = ph < 6.0 ? 'acidic' : ph > 7.5 ? 'alkaline' : 'optimal';
    const translations = {
      acidic: { english: 'Acidic', hindi: 'अम्लीय', hinglish: 'Acidic' },
      alkaline: { english: 'Alkaline', hindi: 'क्षारीय', hinglish: 'Alkaline' },
      optimal: { english: 'Optimal', hindi: 'अनुकूल', hinglish: 'Optimal' }
    };
    return translations[status][language];
  };

  const getMoistureStatus = (moisture, language) => {
    const status = moisture < 25 ? 'low' : moisture > 75 ? 'high' : 'good';
    const translations = {
      low: { english: 'Low', hindi: 'कम', hinglish: 'Kam' },
      high: { english: 'High', hindi: 'अधिक', hinglish: 'Zyada' },
      good: { english: 'Good', hindi: 'अच्छा', hinglish: 'Accha' }
    };
    return translations[status][language];
  };

  const generateHealthRecommendation = (healthData, language) => {
    const health = healthData.overallHealth;
    
    if (health >= 80) {
      const recommendations = {
        english: "✅ Your soil health is excellent! Continue with current practices and regular monitoring.",
        hindi: "✅ आपकी मिट्टी का स्वास्थ्य उत्कृष्ट है! वर्तमान प्रथाओं और नियमित निगरानी जारी रखें।",
        hinglish: "✅ Aapki soil health excellent hai! Current practices aur regular monitoring continue kariye."
      };
      return recommendations[language];
    } else if (health >= 60) {
      const recommendations = {
        english: "⚠️ Your soil health is good but can be improved. Consider adding organic compost.",
        hindi: "⚠️ आपकी मिट्टी का स्वास्थ्य अच्छा है लेकिन सुधारा जा सकता है। जैविक कंपोस्ट जोड़ने पर विचार करें।",
        hinglish: "⚠️ Aapki soil health achhi hai lekin improve ho sakti hai. Organic compost add karne ka socho."
      };
      return recommendations[language];
    } else {
      const recommendations = {
        english: "🚨 Your soil needs attention! Consider soil amendment with organic matter and proper pH adjustment.",
        hindi: "🚨 आपकी मिट्टी पर ध्यान देने की जरूरत है! जैविक पदार्थ और उचित पीएच समायोजन के साथ मिट्टी सुधार पर विचार करें।",
        hinglish: "🚨 Aapki soil ko attention ki zarurat hai! Organic matter aur proper pH adjustment ke saath soil amendment karo."
      };
      return recommendations[language];
    }
  };

  const generateSuggestions = (category, language) => {
    const suggestionMap = {
      phLevels: {
        english: ["How to adjust pH?", "pH testing methods", "Lime vs sulfur"],
        hindi: ["पीएच कैसे समायोजित करें?", "पीएच परीक्षण विधियां", "चूना बनाम गंधक"],
        hinglish: ["pH kaise adjust karein?", "pH testing methods", "Lime vs sulfur"]
      },
      nutrients: {
        english: ["NPK fertilizers", "Organic vs chemical", "Nutrient deficiency signs"],
        hindi: ["एनपीके उर्वरक", "जैविक बनाम रासायनिक", "पोषक तत्वों की कमी के संकेत"],
        hinglish: ["NPK fertilizers", "Organic vs chemical", "Nutrient deficiency signs"]
      }
    };

    return suggestionMap[category]?.[language] || getDefaultSuggestions(language);
  };

  const getDefaultSuggestions = (language) => {
    const defaults = {
      english: ["Soil pH help", "Nutrient guide", "Testing methods", "Soil improvement"],
      hindi: ["मिट्टी पीएच सहायता", "पोषक तत्व गाइड", "परीक्षण विधियां", "मिट्टी सुधार"],
      hinglish: ["Soil pH help", "Nutrient guide", "Testing methods", "Mitti improvement"]
    };
    return defaults[language] || defaults.english;
  };

  const getErrorResponse = (language) => {
    const errors = {
      english: "Sorry, I'm having trouble processing your request. Please try again or ask about soil pH, nutrients, or testing.",
      hindi: "क्षमा करें, मुझे आपका अनुरोध संसाधित करने में परेशानी हो रही है। कृपया पुनः प्रयास करें या मिट्टी के पीएच, पोषक तत्व या परीक्षण के बारे में पूछें।",
      hinglish: "Sorry, mujhe aapka request process karne mein problem ho rahi hai. Please try again ya soil pH, nutrients ya testing ke bare mein poochiye."
    };
    return errors[language] || errors.english;
  };

  const handleFeedback = (messageId, isHelpful) => {
    const message = messages.find(m => m.id === messageId);
    if (message) {
      knowledgeBase.addUserInteraction(
        message.text,
        message.text,
        isHelpful
      );
    }
  };

  const handleSuggestionClick = (suggestion) => {
    setInputText(suggestion);
    handleSendMessage();
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  if (!isVisible) return null;

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.8, y: 100 }}
      animate={{ opacity: 1, scale: 1, y: 0 }}
      exit={{ opacity: 0, scale: 0.8, y: 100 }}
      className={`fixed bottom-4 right-4 w-80 ${isMinimized ? 'h-16' : 'h-96'} ${getColor('bg.secondary')} ${getColor('shadow')} rounded-2xl ${getColor('border.primary')} border transition-all duration-300 z-50 flex flex-col`}
    >
      {/* Header */}
      <div className={`flex items-center justify-between p-4 ${getColor('border.primary')} border-b rounded-t-2xl ${getColor('bg.tertiary')}`}>
        <div className="flex items-center space-x-3">
          <div className="w-8 h-8 bg-gradient-to-r from-green-500 to-blue-500 rounded-full flex items-center justify-center">
            <Bot className="w-4 h-4 text-white" />
          </div>
          <div>
            <h3 className={`font-semibold ${getColor('text.primary')} text-sm`}>
              Soil Analysis AI
            </h3>
            <p className={`text-xs ${getColor('text.tertiary')}`}>
              {currentLanguage === 'hindi' ? 'ऑनलाइन' : 
               currentLanguage === 'hinglish' ? 'Online' : 'Online'}
            </p>
          </div>
        </div>
        <div className="flex items-center space-x-2">
          <button
            onClick={() => setIsMinimized(!isMinimized)}
            className={`p-2 hover:${getColor('bg.primary')} rounded-lg transition-colors ${getColor('text.secondary')}`}
          >
            {isMinimized ? <Maximize2 className="w-4 h-4" /> : <Minimize2 className="w-4 h-4" />}
          </button>
          <button
            onClick={onToggle}
            className={`p-2 hover:${getColor('bg.primary')} rounded-lg transition-colors ${getColor('text.secondary')}`}
          >
            <X className="w-4 h-4" />
          </button>
        </div>
      </div>

      {!isMinimized && (
        <>
          {/* Messages */}
          <div className="flex-1 overflow-y-auto p-4 space-y-4">
            {messages.map((message) => (
              <div
                key={message.id}
                className={`flex ${message.type === 'user' ? 'justify-end' : 'justify-start'}`}
              >
                <div
                  className={`max-w-[80%] rounded-2xl p-3 ${
                    message.type === 'user'
                      ? 'bg-gradient-to-r from-green-500 to-blue-500 text-white'
                      : `${getColor('bg.tertiary')} ${getColor('text.primary')}`
                  }`}
                >
                  <div className="flex items-start space-x-2">
                    {message.type === 'bot' && (
                      <Bot className="w-4 h-4 mt-1 flex-shrink-0 text-green-500" />
                    )}
                    <div className="flex-1">
                      <p className="text-sm whitespace-pre-wrap">{message.text}</p>
                      
                      {/* Suggestions */}
                      {message.suggestions && message.suggestions.length > 0 && (
                        <div className="mt-2 flex flex-wrap gap-1">
                          {message.suggestions.slice(0, 3).map((suggestion, index) => (
                            <button
                              key={index}
                              onClick={() => handleSuggestionClick(suggestion)}
                              className="text-xs px-2 py-1 bg-green-100 dark:bg-green-800 text-green-700 dark:text-green-300 rounded-full hover:bg-green-200 dark:hover:bg-green-700 transition-colors"
                            >
                              {suggestion}
                            </button>
                          ))}
                        </div>
                      )}
                      
                      {/* Feedback buttons for bot messages */}
                      {message.type === 'bot' && (
                        <div className="mt-2 flex space-x-2">
                          <button
                            onClick={() => handleFeedback(message.id, true)}
                            className={`p-1 rounded ${getColor('text.tertiary')} hover:text-green-500 transition-colors`}
                          >
                            <ThumbsUp className="w-3 h-3" />
                          </button>
                          <button
                            onClick={() => handleFeedback(message.id, false)}
                            className={`p-1 rounded ${getColor('text.tertiary')} hover:text-red-500 transition-colors`}
                          >
                            <ThumbsDown className="w-3 h-3" />
                          </button>
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              </div>
            ))}
            
            {/* Typing indicator */}
            {isTyping && (
              <div className="flex justify-start">
                <div className={`rounded-2xl p-3 ${getColor('bg.tertiary')}`}>
                  <div className="flex items-center space-x-2">
                    <Bot className="w-4 h-4 text-green-500" />
                    <div className="flex space-x-1">
                      <div className="w-2 h-2 bg-green-500 rounded-full animate-bounce"></div>
                      <div className="w-2 h-2 bg-green-500 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
                      <div className="w-2 h-2 bg-green-500 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                    </div>
                  </div>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {/* Input */}
          <div className={`p-4 ${getColor('border.primary')} border-t`}>
            <div className="flex items-center space-x-2">
              <input
                type="text"
                value={inputText}
                onChange={(e) => setInputText(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder={
                  currentLanguage === 'hindi' ? 'अपना प्रश्न यहाँ लिखें...' :
                  currentLanguage === 'hinglish' ? 'Apna question yahan likhiye...' :
                  'Type your question here...'
                }
                className={`flex-1 px-3 py-2 ${getColor('bg.primary')} ${getColor('border.primary')} border rounded-xl focus:outline-none focus:ring-2 focus:ring-green-500 ${getColor('text.primary')} placeholder-gray-400`}
              />
              <button
                onClick={handleSendMessage}
                disabled={!inputText.trim()}
                className="p-2 bg-gradient-to-r from-green-500 to-blue-500 text-white rounded-xl hover:from-green-600 hover:to-blue-600 disabled:opacity-50 disabled:cursor-not-allowed transition-all"
              >
                <Send className="w-4 h-4" />
              </button>
            </div>
          </div>
        </>
      )}
    </motion.div>
  );
};

export default ChatBot;