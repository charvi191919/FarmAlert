import React from 'react';
import { Link } from 'react-router-dom';

const LandingPage = () => {
  return (
    <div className="min-h-screen bg-white">
      <nav className="bg-white border-b border-gray-100 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-green-600 rounded-xl flex items-center justify-center text-white text-xl">
                🌾
              </div>
              <span className="text-xl font-bold text-gray-900">FarmAlert</span>
            </div>
            <div className="flex items-center gap-4">
              <Link to="/login" className="text-gray-600 hover:text-gray-900 font-medium">Login</Link>
              <Link to="/register" className="bg-green-600 hover:bg-green-700 text-white font-semibold py-2.5 px-6 rounded-lg transition-all">Get Started</Link>
            </div>
          </div>
        </div>
      </nav>
      
      <section className="relative overflow-hidden bg-gradient-to-br from-green-50 via-white to-emerald-50 py-20 lg:py-32">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid lg:grid-cols-2 gap-12 items-center">
            <div>
              <div className="inline-flex items-center gap-2 px-4 py-2 bg-green-100 text-green-800 rounded-full text-sm font-medium mb-6">
                <span className="w-2 h-2 bg-green-600 rounded-full animate-pulse"></span>
                Free for Indian Farmers
              </div>
              <h1 className="text-4xl lg:text-6xl font-bold text-gray-900 leading-tight mb-6">
                Never Miss the <span className="bg-clip-text text-transparent bg-gradient-to-r from-green-600 to-emerald-600">Best Price</span> for Your Crops
              </h1>
              <p className="text-lg text-gray-600 mb-8 leading-relaxed">
                FarmAlert monitors mandi prices daily and alerts you instantly when your crop reaches the target price. Make informed selling decisions and maximize your income.
              </p>
              <div className="flex flex-col sm:flex-row gap-4">
                <Link to="/register" className="bg-green-600 hover:bg-green-700 text-white font-semibold py-4 px-8 rounded-xl transition-all shadow-lg hover:shadow-xl text-center">
                  Create Free Account →
                </Link>
                <Link to="/login" className="bg-white hover:bg-gray-50 text-gray-700 font-semibold py-4 px-8 rounded-xl border border-gray-300 transition-all text-center">
                  Already Registered? Login
                </Link>
              </div>
            </div>
            <div className="relative">
              <div className="absolute inset-0 bg-gradient-to-r from-green-200 to-emerald-200 rounded-3xl transform rotate-3 opacity-30"></div>
              <div className="relative bg-white rounded-2xl shadow-xl border border-gray-100 p-8">
                <div className="flex items-center justify-between mb-6">
                  <h3 className="text-lg font-semibold text-gray-900">Sample Alert</h3>
                  <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">Active</span>
                </div>
                <div className="space-y-4">
                  <div className="flex justify-between items-center p-4 bg-gray-50 rounded-lg">
                    <div><p className="text-sm text-gray-500">Crop</p><p className="font-semibold text-gray-900">Wheat</p></div>
                    <span className="text-2xl">🌾</span>
                  </div>
                  <div className="flex justify-between items-center p-4 bg-gray-50 rounded-lg">
                    <div><p className="text-sm text-gray-500">Market</p><p className="font-semibold text-gray-900">Karnal, Haryana</p></div>
                    <span className="text-2xl">📍</span>
                  </div>
                  <div className="flex justify-between items-center p-4 bg-gray-50 rounded-lg">
                    <div><p className="text-sm text-gray-500">Target Price</p><p className="font-semibold text-gray-900">₹2,500/quintal</p></div>
                    <span className="text-2xl">💰</span>
                  </div>
                  <div className="p-4 bg-green-50 border border-green-200 rounded-lg">
                    <div className="flex items-center gap-2 text-green-800">
                      <span>🔔</span>
                      <span className="font-medium">Current: ₹2,450/quintal</span>
                    </div>
                    <p className="text-sm text-green-600 mt-1">Just ₹50 away from your target!</p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>
      
      <section className="py-20 bg-gray-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-3xl lg:text-4xl font-bold text-gray-900 mb-4">How FarmAlert Works</h2>
            <p className="text-lg text-gray-600 max-w-2xl mx-auto">Set up your price alert in 4 simple steps</p>
          </div>
          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-8">
            {[
              {icon: '🌱', title: 'Select Crop', desc: '200+ commodities'},
              {icon: '📍', title: 'Choose Mandi', desc: '3000+ markets'},
              {icon: '💰', title: 'Set Target', desc: 'Your desired price'},
              {icon: '🔔', title: 'Get Alerted', desc: 'SMS or Email'}
            ].map((step, index) => (
              <div key={index} className="bg-white rounded-xl shadow-sm border border-gray-100 p-6 text-center hover:shadow-md transition-shadow">
                <div className="text-4xl mb-4">{step.icon}</div>
                <div className="w-8 h-8 bg-green-600 text-white rounded-full flex items-center justify-center font-bold text-sm mx-auto -mt-8 mb-4 border-4 border-white">{index + 1}</div>
                <h3 className="text-lg font-semibold text-gray-900 mb-2">{step.title}</h3>
                <p className="text-gray-600 text-sm">{step.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>
      
      <section className="py-20 bg-green-600">
        <div className="max-w-4xl mx-auto px-4 text-center">
          <h2 className="text-3xl lg:text-4xl font-bold text-white mb-6">Start Monitoring Crop Prices Today</h2>
          <p className="text-green-100 text-lg mb-8">Join thousands of farmers making smarter selling decisions</p>
          <Link to="/register" className="inline-block bg-white text-green-700 font-bold py-4 px-8 rounded-xl hover:bg-green-50 transition-colors shadow-lg">
            Create Free Account →
          </Link>
        </div>
      </section>
      
      <footer className="bg-gray-900 text-gray-400 py-12">
        <div className="max-w-7xl mx-auto px-4 text-center">
          <p>© 2026 FarmAlert. Empowering Indian Farmers with Market Intelligence.</p>
        </div>
      </footer>
    </div>
  );
};

export default LandingPage;