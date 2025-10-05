import React from 'react';
import { motion } from 'framer-motion';
import { Bot } from 'lucide-react';

const ChatBotToggle = ({ onClick, hasNotification = false }) => {

  return (
    <motion.button
      onClick={onClick}
      whileHover={{ scale: 1.1 }}
      whileTap={{ scale: 0.9 }}
      className="fixed bottom-4 right-4 w-14 h-14 bg-gradient-to-r from-green-500 to-blue-500 text-white rounded-full shadow-lg hover:shadow-xl transition-all duration-200 z-40 flex items-center justify-center"
      initial={{ scale: 0 }}
      animate={{ scale: 1 }}
      transition={{ delay: 1, type: "spring", stiffness: 200 }}
    >
      <div className="relative">
        <Bot className="w-6 h-6" />
        {hasNotification && (
          <motion.div
            initial={{ scale: 0 }}
            animate={{ scale: 1 }}
            transition={{ repeat: Infinity, duration: 2 }}
            className="absolute -top-1 -right-1 w-3 h-3 bg-red-500 rounded-full border-2 border-white"
          />
        )}
      </div>
      
      {/* Pulse animation */}
      <div className="absolute inset-0 rounded-full bg-gradient-to-r from-green-500 to-blue-500 animate-ping opacity-20" />
    </motion.button>
  );
};

export default ChatBotToggle;