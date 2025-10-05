// Language detection and translation utilities for multilingual chatbot

// Common Hinglish and Hindi patterns
const hindiPatterns = {
  // Hindi words commonly used in soil analysis context
  hindi: [
    'मिट्टी', 'मृदा', 'जमीन', 'खेत', 'फसल', 'पौधा', 'पेड़', 'बीज', 'पानी', 'सिंचाई',
    'खाद', 'उर्वरक', 'कीटनाशक', 'रोग', 'कीड़े', 'नमी', 'तापमान', 'पीएच', 'नाइट्रोजन',
    'फास्फोरस', 'पोटैशियम', 'स्वस्थ', 'अच्छा', 'बुरा', 'समस्या', 'सुधार', 'विश्लेषण'
  ],
  
  // Hinglish patterns (Hindi words in English script)
  hinglish: [
    'mitti', 'mridha', 'jameen', 'khet', 'fasal', 'paudha', 'ped', 'beej', 'paani', 'sinchai',
    'khaad', 'urvarak', 'keetanashak', 'rog', 'keede', 'nami', 'temperature', 'ph', 'nitrogen',
    'phosphorus', 'potassium', 'swasth', 'accha', 'bura', 'samasya', 'sudhar', 'vishleshan',
    'kaise', 'kya', 'kyun', 'kab', 'kahan', 'kaun', 'kitna', 'batao', 'batiye', 'help',
    'madad', 'samjhao', 'dekho', 'check', 'karo', 'analyse', 'analysis'
  ],
  
  // Common question words in Hindi/Hinglish
  questionWords: [
    'kya', 'kaise', 'kyun', 'kab', 'kahan', 'kaun', 'kitna', 'kyon', 'क्या', 'कैसे', 
    'क्यों', 'कब', 'कहाँ', 'कौन', 'कितना', 'कैसा', 'कितनी', 'कहा', 'batao', 'batiye'
  ]
};

// Soil analysis keywords in multiple languages
const soilKeywords = {
  english: [
    'soil', 'analysis', 'health', 'ph', 'nitrogen', 'phosphorus', 'potassium', 'moisture',
    'temperature', 'nutrients', 'fertility', 'organic', 'mineral', 'test', 'crop', 'plant',
    'grow', 'cultivation', 'farming', 'agriculture', 'irrigation', 'fertilizer', 'compost'
  ],
  
  hindi: [
    'मिट्टी', 'विश्लेषण', 'स्वास्थ्य', 'पीएच', 'नाइट्रोजन', 'फास्फोरस', 'पोटैशियम', 'नमी',
    'तापमान', 'पोषक', 'उर्वरता', 'जैविक', 'खनिज', 'परीक्षण', 'फसल', 'पौधा',
    'उगाना', 'खेती', 'कृषि', 'सिंचाई', 'उर्वरक', 'कंपोस्ट'
  ],
  
  hinglish: [
    'mitti', 'analysis', 'health', 'ph', 'nitrogen', 'phosphorus', 'potassium', 'nami',
    'temperature', 'nutrients', 'fertility', 'organic', 'mineral', 'test', 'fasal', 'paudha',
    'ugana', 'kheti', 'krishi', 'sinchai', 'urvarak', 'compost'
  ]
};

// Language detection function
export const detectLanguage = (text) => {
  const lowerText = text.toLowerCase();
  
  // Check for Hindi script
  const hindiScript = /[\u0900-\u097F]/;
  if (hindiScript.test(text)) {
    return 'hindi';
  }
  
  // Check for Hinglish patterns
  let hinglishScore = 0;
  let englishScore = 0;
  
  hindiPatterns.hinglish.forEach(word => {
    if (lowerText.includes(word)) hinglishScore++;
  });
  
  hindiPatterns.questionWords.forEach(word => {
    if (lowerText.includes(word)) hinglishScore += 2;
  });
  
  // Check for English patterns
  const words = lowerText.split(/\s+/);
  words.forEach(word => {
    if (soilKeywords.english.includes(word)) englishScore++;
  });
  
  // Determine language based on scores
  if (hinglishScore > englishScore) {
    return 'hinglish';
  } else if (hinglishScore > 0 && englishScore > 0) {
    return 'mixed';
  } else if (englishScore > 0) {
    return 'english';
  } else {
    return 'unknown';
  }
};

// Translation mappings for common phrases
const translations = {
  // English to Hindi/Hinglish responses
  responses: {
    greeting: {
      english: "Hello! I'm your Soil Analysis Assistant. How can I help you today?",
      hindi: "नमस्ते! मैं आपका मिट्टी विश्लेषण सहायक हूँ। आज मैं आपकी कैसे सहायता कर सकता हूँ?",
      hinglish: "Namaste! Main aapka soil analysis assistant hun. Aaj main aapki kaise madad kar sakta hun?"
    },
    
    soilHealth: {
      english: "Soil health depends on pH, nutrients, moisture, and organic matter. What specific aspect would you like to know about?",
      hindi: "मिट्टी का स्वास्थ्य पीएच, पोषक तत्व, नमी और जैविक पदार्थ पर निर्भर करता है। आप किस विशिष्ट पहलू के बारे में जानना चाहते हैं?",
      hinglish: "Soil ka health pH, nutrients, moisture aur organic matter par depend karta hai. Aap kis specific aspect ke bare mein jana chahte hain?"
    },
    
    phLevel: {
      english: "pH level measures soil acidity/alkalinity. Optimal pH for most crops is 6.0-7.5. Would you like to know how to improve your soil pH?",
      hindi: "पीएच स्तर मिट्टी की अम्लता/क्षारीयता को मापता है। अधिकांश फसलों के लिए अनुकूल पीएच 6.0-7.5 है। क्या आप जानना चाहते हैं कि अपनी मिट्टी का पीएच कैसे सुधारें?",
      hinglish: "pH level mitti ki acidity/alkalinity ko measure karta hai. Most crops ke liye optimal pH 6.0-7.5 hai. Kya aap jana chahte hain ki apni soil ka pH kaise improve karein?"
    },
    
    nutrients: {
      english: "The three main nutrients are NPK - Nitrogen (N) for leafy growth, Phosphorus (P) for roots and flowers, Potassium (K) for overall plant health.",
      hindi: "तीन मुख्य पोषक तत्व एनपीके हैं - नाइट्रोजन (N) पत्तेदार विकास के लिए, फास्फोरस (P) जड़ों और फूलों के लिए, पोटैशियम (K) समग्र पौधे के स्वास्थ्य के लिए।",
      hinglish: "Teen main nutrients hain NPK - Nitrogen (N) leafy growth ke liye, Phosphorus (P) roots aur flowers ke liye, Potassium (K) overall plant health ke liye."
    },
    
    howToImprove: {
      english: "To improve soil health: 1) Add organic compost 2) Maintain proper pH 3) Ensure good drainage 4) Regular testing 5) Crop rotation",
      hindi: "मिट्टी के स्वास्थ्य को सुधारने के लिए: 1) जैविक कंपोस्ट जोड़ें 2) उचित पीएच बनाए रखें 3) अच्छी जल निकासी सुनिश्चित करें 4) नियमित परीक्षण 5) फसल चक्र",
      hinglish: "Soil health improve karne ke liye: 1) Organic compost add karein 2) Proper pH maintain karein 3) Achhi drainage ensure karein 4) Regular testing 5) Crop rotation"
    },
    
    notUnderstood: {
      english: "I'm sorry, I didn't quite understand your question. Could you please rephrase it or ask about soil pH, nutrients, moisture, or general soil health?",
      hindi: "क्षमा करें, मैं आपका प्रश्न पूरी तरह समझ नहीं पाया। क्या आप कृपया इसे दूसरे शब्दों में कह सकते हैं या मिट्टी के पीएच, पोषक तत्व, नमी या सामान्य मिट्टी स्वास्थ्य के बारे में पूछ सकते हैं?",
      hinglish: "Sorry, main aapka question puri tarah samajh nahi paaya. Kya aap please isse dusre shabdon mein keh sakte hain ya soil pH, nutrients, moisture ya general soil health ke bare mein pooch sakte hain?"
    }
  },
  
  // Common word translations
  words: {
    'soil': { hindi: 'मिट्टी', hinglish: 'mitti' },
    'health': { hindi: 'स्वास्थ्य', hinglish: 'health' },
    'analysis': { hindi: 'विश्लेषण', hinglish: 'analysis' },
    'ph': { hindi: 'पीएच', hinglish: 'pH' },
    'nutrients': { hindi: 'पोषक तत्व', hinglish: 'nutrients' },
    'moisture': { hindi: 'नमी', hinglish: 'nami' },
    'temperature': { hindi: 'तापमान', hinglish: 'temperature' },
    'crop': { hindi: 'फसल', hinglish: 'fasal' },
    'plant': { hindi: 'पौधा', hinglish: 'paudha' },
    'water': { hindi: 'पानी', hinglish: 'paani' },
    'fertilizer': { hindi: 'उर्वरक', hinglish: 'urvarak' },
    'organic': { hindi: 'जैविक', hinglish: 'organic' },
    'test': { hindi: 'परीक्षण', hinglish: 'test' },
    'improve': { hindi: 'सुधारना', hinglish: 'improve karna' },
    'good': { hindi: 'अच्छा', hinglish: 'accha' },
    'bad': { hindi: 'बुरा', hinglish: 'bura' },
    'help': { hindi: 'सहायता', hinglish: 'madad' },
    'how': { hindi: 'कैसे', hinglish: 'kaise' },
    'what': { hindi: 'क्या', hinglish: 'kya' },
    'why': { hindi: 'क्यों', hinglish: 'kyun' },
    'when': { hindi: 'कब', hinglish: 'kab' }
  }
};

// Get appropriate response based on detected language
export const getLocalizedResponse = (responseKey, detectedLanguage = 'english') => {
  const response = translations.responses[responseKey];
  if (!response) return translations.responses.notUnderstood[detectedLanguage] || translations.responses.notUnderstood.english;
  
  return response[detectedLanguage] || response.english;
};

// Extract keywords from text in any language
export const extractKeywords = (text, language = 'english') => {
  const lowerText = text.toLowerCase();
  const keywords = [];
  
  // Check all language keyword sets
  Object.keys(soilKeywords).forEach(lang => {
    soilKeywords[lang].forEach(keyword => {
      if (lowerText.includes(keyword.toLowerCase())) {
        keywords.push({ word: keyword, language: lang });
      }
    });
  });
  
  return keywords;
};

// Translate common terms
export const translateTerm = (term, targetLanguage = 'english') => {
  const lowerTerm = term.toLowerCase();
  const translation = translations.words[lowerTerm];
  
  if (translation && translation[targetLanguage]) {
    return translation[targetLanguage];
  }
  
  return term; // Return original if no translation found
};

// Check if text is asking a question
export const isQuestion = (text) => {
  const questionIndicators = [
    '?', 'kya', 'kaise', 'kyun', 'kab', 'kahan', 'kaun', 'kitna',
    'what', 'how', 'why', 'when', 'where', 'who', 'which',
    'क्या', 'कैसे', 'क्यों', 'कब', 'कहाँ', 'कौन', 'कितना',
    'batao', 'batiye', 'bolo', 'kahiye', 'samjhao'
  ];
  
  return questionIndicators.some(indicator => 
    text.toLowerCase().includes(indicator.toLowerCase())
  );
};

export default {
  detectLanguage,
  getLocalizedResponse,
  extractKeywords,
  translateTerm,
  isQuestion,
  hindiPatterns,
  soilKeywords,
  translations
};