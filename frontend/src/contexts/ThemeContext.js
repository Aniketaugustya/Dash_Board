import React, { createContext, useContext, useState, useEffect } from 'react';

const ThemeContext = createContext();

export const useTheme = () => {
  const context = useContext(ThemeContext);
  if (!context) {
    throw new Error('useTheme must be used within a ThemeProvider');
  }
  return context;
};

export const ThemeProvider = ({ children }) => {
  const [isDark, setIsDark] = useState(() => {
    // Check localStorage first
    const saved = localStorage.getItem('soil-analysis-theme');
    if (saved) {
      return saved === 'dark';
    }
    // Fall back to system preference
    return window.matchMedia('(prefers-color-scheme: dark)').matches;
  });

  useEffect(() => {
    // Update localStorage when theme changes
    localStorage.setItem('soil-analysis-theme', isDark ? 'dark' : 'light');
    
    // Update document class for global styling
    if (isDark) {
      document.documentElement.classList.add('dark');
    } else {
      document.documentElement.classList.remove('dark');
    }
  }, [isDark]);

  const toggleTheme = () => {
    setIsDark(!isDark);
  };

  const theme = {
    isDark,
    toggleTheme,
    colors: {
      // Light mode colors
      light: {
        bg: {
          primary: 'bg-gray-50',
          secondary: 'bg-white',
          tertiary: 'bg-gray-100',
          accent: 'bg-gradient-to-br from-blue-50 to-indigo-100'
        },
        text: {
          primary: 'text-gray-900',
          secondary: 'text-gray-600',
          tertiary: 'text-gray-500',
          accent: 'text-blue-600'
        },
        border: {
          primary: 'border-gray-200',
          secondary: 'border-gray-300',
          accent: 'border-blue-200'
        },
        shadow: 'shadow-lg',
        ring: 'ring-blue-500'
      },
      // Dark mode colors
      dark: {
        bg: {
          primary: 'bg-gray-900',
          secondary: 'bg-gray-800',
          tertiary: 'bg-gray-700',
          accent: 'bg-gradient-to-br from-gray-900 to-blue-900'
        },
        text: {
          primary: 'text-gray-100',
          secondary: 'text-gray-300',
          tertiary: 'text-gray-400',
          accent: 'text-blue-400'
        },
        border: {
          primary: 'border-gray-700',
          secondary: 'border-gray-600',
          accent: 'border-blue-600'
        },
        shadow: 'shadow-2xl shadow-black/20',
        ring: 'ring-blue-400'
      }
    }
  };

  const getColor = (colorPath) => {
    const mode = isDark ? 'dark' : 'light';
    const keys = colorPath.split('.');
    let value = theme.colors[mode];
    
    for (const key of keys) {
      value = value[key];
      if (!value) break;
    }
    
    return value || '';
  };

  return (
    <ThemeContext.Provider value={{ ...theme, getColor }}>
      {children}
    </ThemeContext.Provider>
  );
};