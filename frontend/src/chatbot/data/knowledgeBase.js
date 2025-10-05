// Comprehensive knowledge base for soil analysis chatbot with auto-update capability

// Knowledge base structure
export class KnowledgeBase {
  constructor() {
    this.data = {
      // Last updated timestamp
      lastUpdated: new Date().toISOString(),
      version: '1.0.0',
      
      // Core knowledge categories
      categories: {
        soilBasics: {
          title: 'Soil Basics',
          keywords: ['soil', 'mitti', 'basics', 'foundation'],
          responses: {
            english: [
              "Soil is a complex mixture of minerals, organic matter, water, and air that supports plant life.",
              "Healthy soil contains about 45% minerals, 25% water, 25% air, and 5% organic matter.",
              "Soil formation takes hundreds to thousands of years through weathering of rocks and organic decomposition."
            ],
            hindi: [
              "मिट्टी खनिज, जैविक पदार्थ, पानी और हवा का एक जटिल मिश्रण है जो पौधों के जीवन को बनाए रखती है।",
              "स्वस्थ मिट्टी में लगभग 45% खनिज, 25% पानी, 25% हवा और 5% जैविक पदार्थ होता है।"
            ],
            hinglish: [
              "Soil ek complex mixture hai minerals, organic matter, paani aur hawa ka jo plants ki life support karta hai.",
              "Healthy soil mein lagbhag 45% minerals, 25% paani, 25% hawa aur 5% organic matter hota hai."
            ]
          }
        },
        
        phLevels: {
          title: 'pH Levels',
          keywords: ['ph', 'acidity', 'alkaline', 'neutral'],
          responses: {
            english: [
              "pH measures soil acidity/alkalinity on a scale of 0-14. 7 is neutral, below 7 is acidic, above 7 is alkaline.",
              "Most crops prefer slightly acidic to neutral soil (pH 6.0-7.0).",
              "To raise pH (make less acidic): add lime. To lower pH (make more acidic): add sulfur or organic matter.",
              "pH affects nutrient availability - some nutrients become unavailable in very acidic or alkaline conditions."
            ],
            hindi: [
              "पीएच 0-14 के पैमाने पर मिट्टी की अम्लता/क्षारीयता मापता है। 7 तटस्थ है, 7 से कम अम्लीय, 7 से अधिक क्षारीय।",
              "अधिकांश फसलें हल्की अम्लीय से तटस्थ मिट्टी (पीएच 6.0-7.0) पसंद करती हैं।",
              "पीएच बढ़ाने के लिए चूना डालें। पीएच घटाने के लिए गंधक या जैविक पदार्थ डालें।"
            ],
            hinglish: [
              "pH 0-14 ke scale par soil ki acidity/alkalinity measure karta hai. 7 neutral hai, 7 se kam acidic, 7 se zyada alkaline.",
              "Most crops slightly acidic se neutral soil (pH 6.0-7.0) prefer karti hain.",
              "pH badhane ke liye lime add karein. pH kam karne ke liye sulfur ya organic matter add karein."
            ]
          }
        },
        
        nutrients: {
          title: 'Soil Nutrients',
          keywords: ['nutrients', 'npk', 'nitrogen', 'phosphorus', 'potassium', 'fertilizer'],
          responses: {
            english: [
              "NPK are the three primary nutrients: Nitrogen (N) for leafy growth, Phosphorus (P) for root development and flowering, Potassium (K) for overall plant health and disease resistance.",
              "Secondary nutrients include Calcium (Ca), Magnesium (Mg), and Sulfur (S).",
              "Micronutrients like Iron, Zinc, Manganese are needed in small amounts but are essential.",
              "Organic compost provides slow-release nutrients and improves soil structure.",
              "Over-fertilization can harm plants and contaminate groundwater."
            ],
            hindi: [
              "एनपीके तीन मुख्य पोषक तत्व हैं: नाइट्रोजन (N) पत्तेदार विकास के लिए, फास्फोरस (P) जड़ों और फूलों के लिए, पोटैशियम (K) संपूर्ण पौधे के स्वास्थ्य के लिए।",
              "द्वितीयक पोषक तत्वों में कैल्शियम, मैग्नीशियम और सल्फर शामिल हैं।",
              "जैविक कंपोस्ट धीमी गति से पोषक तत्व प्रदान करता है और मिट्टी की संरचना में सुधार करता है।"
            ],
            hinglish: [
              "NPK teen main nutrients hain: Nitrogen (N) leafy growth ke liye, Phosphorus (P) roots aur flowers ke liye, Potassium (K) overall plant health ke liye.",
              "Secondary nutrients mein Calcium, Magnesium aur Sulfur shamil hain.",
              "Organic compost slow-release nutrients provide karta hai aur soil structure improve karta hai."
            ]
          }
        },
        
        soilTesting: {
          title: 'Soil Testing',
          keywords: ['test', 'testing', 'analysis', 'sample', 'lab'],
          responses: {
            english: [
              "Soil testing should be done every 2-3 years or before starting a new garden.",
              "Collect soil samples from 6-8 inches deep, mixing samples from different areas.",
              "Professional lab tests provide detailed nutrient analysis, pH, and organic matter content.",
              "Home test kits can give quick pH and basic nutrient readings.",
              "Best time to test is fall or early spring before planting."
            ],
            hindi: [
              "मिट्टी का परीक्षण हर 2-3 साल में या नया बगीचा शुरू करने से पहले करना चाहिए।",
              "6-8 इंच गहराई से मिट्टी के नमूने लें, विभिन्न क्षेत्रों से नमूने मिलाएं।",
              "व्यावसायिक प्रयोगशाला परीक्षण विस्तृत पोषक तत्व विश्लेषण प्रदान करता है।"
            ],
            hinglish: [
              "Soil testing har 2-3 saal mein ya naya garden start karne se pehle karna chahiye.",
              "6-8 inch depth se soil samples lein, different areas se samples mix karein.",
              "Professional lab tests detailed nutrient analysis provide karte hain."
            ]
          }
        },
        
        commonProblems: {
          title: 'Common Soil Problems',
          keywords: ['problems', 'issues', 'poor', 'bad', 'fix', 'improve'],
          responses: {
            english: [
              "Common soil problems: compaction, poor drainage, nutrient deficiency, pH imbalance, lack of organic matter.",
              "Compacted soil prevents root growth and water infiltration. Solution: add organic matter and avoid walking on wet soil.",
              "Poor drainage leads to root rot. Solution: improve drainage with compost, sand, or raised beds.",
              "Clay soil: heavy, drains poorly. Add organic matter and coarse sand.",
              "Sandy soil: drains too quickly, low nutrients. Add compost and organic matter."
            ],
            hindi: [
              "सामान्य मिट्टी की समस्याएं: संघनन, खराब जल निकासी, पोषक तत्वों की कमी, पीएच असंतुलन।",
              "संकुचित मिट्टी जड़ों की वृद्धि और पानी के प्रवेश को रोकती है। समाधान: जैविक पदार्थ जोड़ें।",
              "खराब जल निकासी से जड़ सड़न होती है। समाधान: कंपोस्ट से जल निकासी में सुधार करें।"
            ],
            hinglish: [
              "Common soil problems: compaction, poor drainage, nutrient deficiency, pH imbalance.",
              "Compacted soil root growth aur water infiltration rokta hai. Solution: organic matter add karein.",
              "Poor drainage se root rot hota hai. Solution: compost se drainage improve karein."
            ]
          }
        },
        
        organicMatter: {
          title: 'Organic Matter',
          keywords: ['organic', 'compost', 'humus', 'decomposition'],
          responses: {
            english: [
              "Organic matter improves soil structure, water retention, and nutrient content.",
              "Compost, aged manure, leaf mold, and cover crops are excellent sources of organic matter.",
              "Organic matter feeds beneficial soil microorganisms that help plants absorb nutrients.",
              "Add 2-4 inches of compost to garden beds annually.",
              "Green manures (cover crops) can be grown specifically to add organic matter."
            ],
            hindi: [
              "जैविक पदार्थ मिट्टी की संरचना, पानी धारण क्षमता और पोषक तत्व सामग्री में सुधार करता है।",
              "कंपोस्ट, पुराना खाद, पत्ती खाद और आवरण फसलें जैविक पदार्थ के उत्कृष्ट स्रोत हैं।",
              "जैविक पदार्थ लाभकारी मिट्टी सूक्ष्मजीवों को खिलाता है जो पौधों को पोषक तत्व अवशोषित करने में मदद करते हैं।"
            ],
            hinglish: [
              "Organic matter soil structure, water retention aur nutrient content improve karta hai.",
              "Compost, aged manure, leaf mold aur cover crops organic matter ke excellent sources hain.",
              "Organic matter beneficial soil microorganisms ko feed karta hai jo plants ko nutrients absorb karne mein help karte hain."
            ]
          }
        }
      },
      
      // Quick responses for common queries
      quickResponses: {
        greeting: {
          triggers: ['hello', 'hi', 'namaste', 'hey', 'help'],
          responses: {
            english: "Hello! I'm your AI Soil Analysis Assistant. I can help you with soil pH, nutrients, testing, and improving soil health. What would you like to know?",
            hindi: "नमस्ते! मैं आपका AI मिट्टी विश्लेषण सहायक हूं। मैं आपकी मिट्टी के pH, पोषक तत्व, परीक्षण और स्वास्थ्य सुधार में मदद कर सकता हूं। आप क्या जानना चाहते हैं?",
            hinglish: "Namaste! Main aapka AI Soil Analysis Assistant hun. Main aapki soil ke pH, nutrients, testing aur health improvement mein madad kar sakta hun. Aap kya jana chahte hain?"
          }
        },
        
        thanks: {
          triggers: ['thank', 'thanks', 'dhanyawad', 'shukriya'],
          responses: {
            english: "You're welcome! Feel free to ask more questions about soil analysis anytime. Happy farming! 🌱",
            hindi: "आपका स्वागत है! मिट्टी विश्लेषण के बारे में कभी भी और प्रश्न पूछने में संकोच न करें। खुशी से खेती करें! 🌱",
            hinglish: "Aapka swagat hai! Soil analysis ke bare mein kabhi bhi aur questions puchiye. Happy farming! 🌱"
          }
        }
      },
      
      // Learning data from user interactions
      learningData: {
        commonQuestions: [],
        userFeedback: [],
        responseAccuracy: {}
      }
    };
    
    this.loadFromStorage();
  }
  
  // Auto-update functionality
  async updateKnowledge() {
    try {
      // Simulate fetching updated knowledge from server
      // In a real implementation, this would fetch from your backend API
      const lastCheck = localStorage.getItem('lastKnowledgeUpdate');
      const now = new Date();
      
      // Check for updates every 24 hours
      if (!lastCheck || (now - new Date(lastCheck)) > 24 * 60 * 60 * 1000) {
        console.log('Checking for knowledge base updates...');
        
        // Simulate update check
        await this.simulateUpdate();
        
        localStorage.setItem('lastKnowledgeUpdate', now.toISOString());
        this.data.lastUpdated = now.toISOString();
        this.saveToStorage();
        
        console.log('Knowledge base updated successfully!');
      }
    } catch (error) {
      console.error('Failed to update knowledge base:', error);
    }
  }
  
  // Simulate knowledge update (replace with real API call)
  async simulateUpdate() {
    return new Promise(resolve => {
      setTimeout(() => {
        // Add new learning from user interactions
        this.optimizeResponses();
        resolve();
      }, 1000);
    });
  }
  
  // Find best response based on query
  findResponse(query, language = 'english') {
    const lowerQuery = query.toLowerCase();
    let bestMatch = null;
    let highestScore = 0;
    
    // Check quick responses first
    for (const [key, responseData] of Object.entries(this.data.quickResponses)) {
      const score = this.calculateMatchScore(lowerQuery, responseData.triggers);
      if (score > highestScore) {
        highestScore = score;
        bestMatch = {
          type: 'quick',
          response: responseData.responses[language] || responseData.responses.english,
          confidence: score
        };
      }
    }
    
    // Check category responses
    for (const [key, category] of Object.entries(this.data.categories)) {
      const score = this.calculateMatchScore(lowerQuery, category.keywords);
      if (score > highestScore) {
        highestScore = score;
        const responses = category.responses[language] || category.responses.english;
        bestMatch = {
          type: 'category',
          response: responses[Math.floor(Math.random() * responses.length)],
          confidence: score,
          category: key
        };
      }
    }
    
    return bestMatch || {
      type: 'fallback',
      response: this.getFallbackResponse(language),
      confidence: 0
    };
  }
  
  // Calculate match score for keywords
  calculateMatchScore(query, keywords) {
    let score = 0;
    keywords.forEach(keyword => {
      if (query.includes(keyword.toLowerCase())) {
        score += keyword.length; // Longer keywords get higher weight
      }
    });
    return score;
  }
  
  // Get fallback response when no good match is found
  getFallbackResponse(language) {
    const fallbacks = {
      english: "I understand you're asking about soil analysis. Could you be more specific? I can help with soil pH, nutrients (NPK), soil testing, organic matter, or common soil problems.",
      hindi: "मैं समझ गया कि आप मिट्टी विश्लेषण के बारे में पूछ रहे हैं। क्या आप और विशिष्ट हो सकते हैं? मैं मिट्टी के pH, पोषक तत्व (NPK), मिट्टी परीक्षण, जैविक पदार्थ या सामान्य मिट्टी की समस्याओं में मदद कर सकता हूं।",
      hinglish: "Main samajh gaya ki aap soil analysis ke bare mein pooch rahe hain. Kya aap aur specific ho sakte hain? Main soil pH, nutrients (NPK), soil testing, organic matter ya common soil problems mein madad kar sakta hun."
    };
    
    return fallbacks[language] || fallbacks.english;
  }
  
  // Learn from user interactions
  addUserInteraction(query, response, wasHelpful) {
    this.data.learningData.commonQuestions.push({
      query,
      timestamp: new Date().toISOString(),
      wasHelpful
    });
    
    // Keep only recent interactions (last 1000)
    if (this.data.learningData.commonQuestions.length > 1000) {
      this.data.learningData.commonQuestions = this.data.learningData.commonQuestions.slice(-1000);
    }
    
    this.saveToStorage();
  }
  
  // Optimize responses based on user feedback
  optimizeResponses() {
    const commonQueries = this.data.learningData.commonQuestions;
    
    // Analyze frequently asked questions
    const queryFrequency = {};
    commonQueries.forEach(interaction => {
      const normalizedQuery = interaction.query.toLowerCase().trim();
      queryFrequency[normalizedQuery] = (queryFrequency[normalizedQuery] || 0) + 1;
    });
    
    // Add new keywords based on frequent queries
    Object.entries(queryFrequency).forEach(([query, frequency]) => {
      if (frequency >= 5) { // Asked 5 or more times
        this.addKeywordFromQuery(query);
      }
    });
  }
  
  // Extract and add keywords from frequent queries
  addKeywordFromQuery(query) {
    const words = query.split(/\s+/).filter(word => word.length > 3);
    
    // Add to relevant categories
    words.forEach(word => {
      for (const [categoryKey, category] of Object.entries(this.data.categories)) {
        const isRelevant = category.keywords.some(keyword => 
          word.includes(keyword) || keyword.includes(word)
        );
        
        if (isRelevant && !category.keywords.includes(word)) {
          category.keywords.push(word);
        }
      }
    });
  }
  
  // Save to local storage
  saveToStorage() {
    try {
      localStorage.setItem('soilChatbotKnowledge', JSON.stringify(this.data));
    } catch (error) {
      console.error('Failed to save knowledge base:', error);
    }
  }
  
  // Load from local storage
  loadFromStorage() {
    try {
      const stored = localStorage.getItem('soilChatbotKnowledge');
      if (stored) {
        const parsedData = JSON.parse(stored);
        // Merge with default data to ensure all properties exist
        this.data = { ...this.data, ...parsedData };
      }
    } catch (error) {
      console.error('Failed to load knowledge base:', error);
    }
  }
  
  // Get statistics
  getStats() {
    return {
      lastUpdated: this.data.lastUpdated,
      version: this.data.version,
      totalCategories: Object.keys(this.data.categories).length,
      totalInteractions: this.data.learningData.commonQuestions.length,
      averageHelpfulness: this.calculateAverageHelpfulness()
    };
  }
  
  // Calculate average helpfulness rating
  calculateAverageHelpfulness() {
    const interactions = this.data.learningData.commonQuestions;
    if (interactions.length === 0) return 0;
    
    const helpfulCount = interactions.filter(i => i.wasHelpful).length;
    return Math.round((helpfulCount / interactions.length) * 100);
  }
}

// Export singleton instance
const knowledgeBaseInstance = new KnowledgeBase();
export default knowledgeBaseInstance;
