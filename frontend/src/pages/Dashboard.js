import React, { useEffect, useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { BarChart2, Activity, Layers, TrendingUp, Calendar, Clock, Zap, Target, ArrowUpRight, Plus } from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';
import { useTheme } from '../contexts/ThemeContext';
import { Link } from 'react-router-dom';

const Dashboard = () => {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [selectedTimeframe, setSelectedTimeframe] = useState('week');
  const { axios, user } = useAuth();
  const { getColor } = useTheme();

  useEffect(() => {
    const fetchStats = async () => {
      try {
        const response = await axios.get('/api/dashboard/stats');
        setStats(response.data);
      } catch (err) {
        setError('Failed to load dashboard stats');
      } finally {
        setLoading(false);
      }
    };

    fetchStats();
  }, [axios]);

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

  const getGreeting = () => {
    const hour = new Date().getHours();
    if (hour < 12) return 'Good morning';
    if (hour < 17) return 'Good afternoon';
    return 'Good evening';
  };

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[70vh] px-4">
        <motion.div
          initial={{ scale: 0.8, opacity: 0 }}
          animate={{ scale: 1, opacity: 1 }}
          className="text-center"
        >
          <div className="relative">
            <div className="w-16 h-16 border-4 border-green-500 border-t-transparent rounded-full animate-spin mx-auto mb-4"></div>
            <div className="absolute inset-0 w-16 h-16 border-4 border-green-200 rounded-full mx-auto"></div>
          </div>
          <motion.h3 
            className={`text-lg font-semibold ${getColor('text.primary')} mb-2`}
            animate={{ opacity: [0.5, 1, 0.5] }}
            transition={{ duration: 2, repeat: Infinity }}
          >
            Loading your dashboard...
          </motion.h3>
          <p className={getColor('text.tertiary')}>Analyzing your soil data</p>
        </motion.div>
      </div>
    );
  }

  if (error) {
    return (
      <motion.div 
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="flex flex-col items-center justify-center min-h-[50vh] px-4"
      >
        <div className="bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-2xl p-8 text-center max-w-md mx-auto">
          <div className="w-16 h-16 bg-red-100 dark:bg-red-800/30 rounded-full flex items-center justify-center mx-auto mb-4">
            <Activity className="w-8 h-8 text-red-500" />
          </div>
          <h3 className="text-lg font-semibold text-red-800 dark:text-red-400 mb-2">Unable to load dashboard</h3>
          <p className="text-red-600 dark:text-red-300 mb-4">{error}</p>
          <button 
            onClick={() => window.location.reload()}
            className="bg-red-500 text-white px-6 py-2 rounded-lg hover:bg-red-600 transition-colors"
          >
            Try Again
          </button>
        </div>
      </motion.div>
    );
  }

  return (
    <div className={`min-h-screen ${getColor('bg.primary')} p-4 sm:p-6 lg:p-8 transition-colors duration-300`}>
      {/* Header Section */}
      <motion.div 
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        className="mb-8"
      >
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between mb-6">
          <div className="mb-4 sm:mb-0">
            <h1 className={`text-2xl sm:text-3xl lg:text-4xl font-bold ${getColor('text.primary')}`}>
              {getGreeting()}, {user?.full_name?.split(' ')[0] || user?.username}! 👋
            </h1>
            <p className={`${getColor('text.secondary')} mt-2`}>Here's what's happening with your soil analyses today.</p>
          </div>
          <Link to="/analysis">
            <motion.button
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              className="bg-gradient-to-r from-green-500 to-green-600 text-white px-6 py-3 rounded-xl font-semibold shadow-lg hover:shadow-xl transition-all duration-200 flex items-center space-x-2"
            >
              <Plus className="w-5 h-5" />
              <span>New Analysis</span>
            </motion.button>
          </Link>
        </div>

        {/* Quick Stats Bar */}
        <div className={`${getColor('bg.secondary')} rounded-2xl p-4 ${getColor('shadow')} ${getColor('border.primary')} border transition-colors duration-300`}>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
            <div className="text-center">
              <div className="text-2xl font-bold text-green-600">{stats?.total_analyses || 0}</div>
              <div className={`text-xs ${getColor('text.tertiary')} uppercase tracking-wide`}>Total Tests</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-blue-600">{stats?.sensor_analyses || 0}</div>
              <div className={`text-xs ${getColor('text.tertiary')} uppercase tracking-wide`}>Sensor</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-purple-600">{stats?.image_analyses || 0}</div>
              <div className={`text-xs ${getColor('text.tertiary')} uppercase tracking-wide`}>Image</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-orange-600">98%</div>
              <div className={`text-xs ${getColor('text.tertiary')} uppercase tracking-wide`}>Accuracy</div>
            </div>
          </div>
        </div>
      </motion.div>

      {/* Stats Cards */}
      <motion.div
        variants={containerVariants}
        initial="hidden"
        animate="visible"
        className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4 sm:gap-6 mb-8"
      >
        <motion.div
          variants={cardVariants}
          whileHover={{ scale: 1.02, y: -5 }}
          className="bg-gradient-to-br from-green-50 to-green-100 rounded-2xl p-6 shadow-sm border border-green-200 relative overflow-hidden"
        >
          <div className="absolute top-0 right-0 w-20 h-20 bg-green-200 rounded-full -translate-y-10 translate-x-10 opacity-20"></div>
          <div className="relative">
            <div className="flex items-center justify-between mb-4">
              <div className="p-3 bg-green-500 rounded-xl">
                <BarChart2 className="w-6 h-6 text-white" />
              </div>
              <ArrowUpRight className="w-4 h-4 text-green-600" />
            </div>
            <p className="text-green-800 text-sm font-medium mb-1">Total Analyses</p>
            <p className="text-3xl font-bold text-green-900">{stats.total_analyses}</p>
            <p className="text-green-600 text-xs mt-2">+12% from last month</p>
          </div>
        </motion.div>

        <motion.div
          variants={cardVariants}
          whileHover={{ scale: 1.02, y: -5 }}
          className="bg-gradient-to-br from-blue-50 to-blue-100 rounded-2xl p-6 shadow-sm border border-blue-200 relative overflow-hidden"
        >
          <div className="absolute top-0 right-0 w-20 h-20 bg-blue-200 rounded-full -translate-y-10 translate-x-10 opacity-20"></div>
          <div className="relative">
            <div className="flex items-center justify-between mb-4">
              <div className="p-3 bg-blue-500 rounded-xl">
                <Activity className="w-6 h-6 text-white" />
              </div>
              <TrendingUp className="w-4 h-4 text-blue-600" />
            </div>
            <p className="text-blue-800 text-sm font-medium mb-1">Sensor Analyses</p>
            <p className="text-3xl font-bold text-blue-900">{stats.sensor_analyses}</p>
            <p className="text-blue-600 text-xs mt-2">Real-time monitoring</p>
          </div>
        </motion.div>

        <motion.div
          variants={cardVariants}
          whileHover={{ scale: 1.02, y: -5 }}
          className="bg-gradient-to-br from-purple-50 to-purple-100 rounded-2xl p-6 shadow-sm border border-purple-200 relative overflow-hidden"
        >
          <div className="absolute top-0 right-0 w-20 h-20 bg-purple-200 rounded-full -translate-y-10 translate-x-10 opacity-20"></div>
          <div className="relative">
            <div className="flex items-center justify-between mb-4">
              <div className="p-3 bg-purple-500 rounded-xl">
                <Layers className="w-6 h-6 text-white" />
              </div>
              <Target className="w-4 h-4 text-purple-600" />
            </div>
            <p className="text-purple-800 text-sm font-medium mb-1">Image Analyses</p>
            <p className="text-3xl font-bold text-purple-900">{stats.image_analyses}</p>
            <p className="text-purple-600 text-xs mt-2">AI-powered vision</p>
          </div>
        </motion.div>

        <motion.div
          variants={cardVariants}
          whileHover={{ scale: 1.02, y: -5 }}
          className="bg-gradient-to-br from-orange-50 to-orange-100 rounded-2xl p-6 shadow-sm border border-orange-200 relative overflow-hidden"
        >
          <div className="absolute top-0 right-0 w-20 h-20 bg-orange-200 rounded-full -translate-y-10 translate-x-10 opacity-20"></div>
          <div className="relative">
            <div className="flex items-center justify-between mb-4">
              <div className="p-3 bg-orange-500 rounded-xl">
                <Zap className="w-6 h-6 text-white" />
              </div>
              <TrendingUp className="w-4 h-4 text-orange-600" />
            </div>
            <p className="text-orange-800 text-sm font-medium mb-1">Success Rate</p>
            <p className="text-3xl font-bold text-orange-900">98.5%</p>
            <p className="text-orange-600 text-xs mt-2">Prediction accuracy</p>
          </div>
        </motion.div>
      </motion.div>

      {/* Recent Analyses Section */}
      <motion.section
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.3 }}
        className="bg-white rounded-2xl shadow-sm border border-gray-100 p-6 sm:p-8"
      >
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between mb-6">
          <div>
            <h2 className="text-xl sm:text-2xl font-bold text-gray-900 mb-2">Recent Analyses</h2>
            <p className="text-gray-600">Your latest soil analysis results</p>
          </div>
          <div className="mt-4 sm:mt-0">
            <div className="flex bg-gray-100 rounded-lg p-1">
              {['week', 'month', 'year'].map((timeframe) => (
                <button
                  key={timeframe}
                  onClick={() => setSelectedTimeframe(timeframe)}
                  className={`px-3 py-1.5 rounded-md text-sm font-medium capitalize transition-colors ${
                    selectedTimeframe === timeframe
                      ? 'bg-white text-gray-900 shadow-sm'
                      : 'text-gray-600 hover:text-gray-900'
                  }`}
                >
                  {timeframe}
                </button>
              ))}
            </div>
          </div>
        </div>

        <AnimatePresence mode="wait">
          {stats.recent_analyses.length === 0 ? (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="text-center py-12"
            >
              <div className="w-16 h-16 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <BarChart2 className="w-8 h-8 text-gray-400" />
              </div>
              <h3 className="text-lg font-semibold text-gray-900 mb-2">No analyses yet</h3>
              <p className="text-gray-600 mb-6">Start analyzing your soil to see insights here</p>
              <Link to="/analysis">
                <motion.button
                  whileHover={{ scale: 1.05 }}
                  whileTap={{ scale: 0.95 }}
                  className="bg-green-500 text-white px-6 py-3 rounded-lg hover:bg-green-600 transition-colors font-medium"
                >
                  Start First Analysis
                </motion.button>
              </Link>
            </motion.div>
          ) : (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="space-y-4"
            >
              {stats.recent_analyses.map((analysis, index) => (
                <motion.div
                  key={analysis.id}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: index * 0.1 }}
                  whileHover={{ scale: 1.01, backgroundColor: "rgb(249 250 251)" }}
                  className="bg-gray-50 rounded-xl p-4 sm:p-6 border border-gray-100 transition-all duration-200"
                >
                  <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between">
                    <div className="flex items-center space-x-4 mb-3 sm:mb-0">
                      <div className={`p-2 rounded-lg ${
                        analysis.analysis_type === 'sensor' 
                          ? 'bg-blue-100 text-blue-600'
                          : 'bg-purple-100 text-purple-600'
                      }`}>
                        {analysis.analysis_type === 'sensor' ? (
                          <Activity className="w-5 h-5" />
                        ) : (
                          <Layers className="w-5 h-5" />
                        )}
                      </div>
                      <div>
                        <h4 className="font-semibold text-gray-900">
                          {analysis.analysis_type === 'sensor' ? 'Sensor Analysis' : 'Image Analysis'}
                        </h4>
                        <div className="flex items-center space-x-4 text-sm text-gray-600 mt-1">
                          <div className="flex items-center space-x-1">
                            <Calendar className="w-3 h-3" />
                            <span>{new Date(analysis.timestamp).toLocaleDateString()}</span>
                          </div>
                          <div className="flex items-center space-x-1">
                            <Clock className="w-3 h-3" />
                            <span>{new Date(analysis.timestamp).toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})}</span>
                          </div>
                        </div>
                      </div>
                    </div>
                    <div className="flex flex-col sm:items-end">
                      <div className={`inline-flex items-center px-3 py-1 rounded-full text-sm font-medium ${
                        analysis.prediction === 'Healthy' 
                          ? 'bg-green-100 text-green-800'
                          : analysis.prediction === 'Moderate Stress'
                          ? 'bg-yellow-100 text-yellow-800'
                          : 'bg-red-100 text-red-800'
                      }`}>
                        {analysis.prediction}
                      </div>
                      <p className="text-sm text-gray-600 mt-1">
                        {(analysis.confidence * 100).toFixed(1)}% confidence
                      </p>
                    </div>
                  </div>
                </motion.div>
              ))}
            </motion.div>
          )}
        </AnimatePresence>
      </motion.section>
    </div>
  );
};

export default Dashboard;
