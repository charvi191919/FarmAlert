import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { dashboardAPI, alertAPI } from '../services/api';
import {
  Bell, TrendingUp, AlertTriangle, CheckCircle, Clock,
  Plus, ArrowRight, Sprout, Activity
} from 'lucide-react';
import toast from 'react-hot-toast';

const Dashboard = () => {
  const [stats, setStats] = useState({
    total: 0, active: 0, triggered: 0, expired: 0, expiring_soon: 0
  });
  const [recentNotifications, setRecentNotifications] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      const [summaryRes, statsRes] = await Promise.all([
        dashboardAPI.getSummary(),
        alertAPI.getStats()
      ]);

      setStats(summaryRes.data.alert_stats);
      setRecentNotifications(summaryRes.data.recent_notifications);
    } catch (error) {
      toast.error('Failed to load dashboard data');
    } finally {
      setLoading(false);
    }
  };

  const statCards = [
    { label: 'Total Alerts', value: stats.total, icon: Bell, color: 'blue' },
    { label: 'Active', value: stats.active, icon: CheckCircle, color: 'green' },
    { label: 'Triggered', value: stats.triggered, icon: TrendingUp, color: 'indigo' },
    { label: 'Expired', value: stats.expired, icon: Clock, color: 'gray' },
  ];

  const getColorClass = (color) => {
    const colors = {
      blue: 'bg-blue-50 text-blue-600',
      green: 'bg-green-50 text-green-600',
      indigo: 'bg-indigo-50 text-indigo-600',
      gray: 'bg-gray-50 text-gray-600',
      red: 'bg-red-50 text-red-600',
      amber: 'bg-amber-50 text-amber-600',
    };
    return colors[color] || colors.gray;
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-green-600"></div>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
          <p className="text-gray-600 mt-1">Monitor your crop price alerts</p>
        </div>
        <Link to="/app/alerts/new" className="btn-primary inline-flex items-center gap-2">
          <Plus className="w-5 h-5" />
          New Alert
        </Link>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {statCards.map((stat) => {
          const Icon = stat.icon;
          return (
            <div key={stat.label} className="stat-card">
              <div className="flex items-center justify-between mb-3">
                <div className={`w-10 h-10 rounded-lg flex items-center justify-center ${getColorClass(stat.color)}`}>
                  <Icon className="w-5 h-5" />
                </div>
              </div>
              <div className="stat-value">{stat.value}</div>
              <div className="stat-label">{stat.label}</div>
            </div>
          );
        })}
      </div>

      {/* Expiring Soon Warning */}
      {stats.expiring_soon > 0 && (
        <div className="bg-amber-50 border border-amber-200 rounded-xl p-4 flex items-center gap-4">
          <div className="w-10 h-10 bg-amber-100 rounded-lg flex items-center justify-center flex-shrink-0">
            <AlertTriangle className="w-5 h-5 text-amber-600" />
          </div>
          <div className="flex-1">
            <h3 className="font-semibold text-amber-900">Alerts Expiring Soon</h3>
            <p className="text-amber-700 text-sm">
              {stats.expiring_soon} alert{stats.expiring_soon > 1 ? 's' : ''} will expire within 3 days. 
              Consider extending or adjusting your target prices.
            </p>
          </div>
          <Link to="/app/alerts" className="text-amber-700 font-medium text-sm hover:underline flex items-center gap-1">
            View <ArrowRight className="w-4 h-4" />
          </Link>
        </div>
      )}

      {/* Quick Actions */}
      <div className="grid md:grid-cols-2 gap-6">
        {/* Create Alert Card */}
        <div className="card bg-gradient-to-br from-green-50 to-emerald-50 border-green-100">
          <div className="flex items-start gap-4">
            <div className="w-12 h-12 bg-green-600 rounded-xl flex items-center justify-center flex-shrink-0">
              <Sprout className="w-6 h-6 text-white" />
            </div>
            <div className="flex-1">
              <h3 className="text-lg font-semibold text-gray-900 mb-2">Create New Alert</h3>
              <p className="text-gray-600 text-sm mb-4">
                Set up a price alert for your crop and get notified when the market reaches your target.
              </p>
              <Link to="/app/alerts/new" className="btn-primary text-sm inline-flex items-center gap-2">
                Create Alert <ArrowRight className="w-4 h-4" />
              </Link>
            </div>
          </div>
        </div>

        {/* Price Explorer Card */}
        <div className="card bg-gradient-to-br from-blue-50 to-indigo-50 border-blue-100">
          <div className="flex items-start gap-4">
            <div className="w-12 h-12 bg-blue-600 rounded-xl flex items-center justify-center flex-shrink-0">
              <TrendingUp className="w-6 h-6 text-white" />
            </div>
            <div className="flex-1">
              <h3 className="text-lg font-semibold text-gray-900 mb-2">Explore Prices</h3>
              <p className="text-gray-600 text-sm mb-4">
                Check current market prices across different mandis before setting your target.
              </p>
              <Link to="/app/prices" className="btn-secondary text-sm inline-flex items-center gap-2 border-blue-200">
                View Prices <ArrowRight className="w-4 h-4" />
              </Link>
            </div>
          </div>
        </div>
      </div>

      {/* Recent Activity */}
      <div className="card">
        <div className="flex items-center justify-between mb-6">
          <h3 className="text-lg font-semibold text-gray-900 flex items-center gap-2">
            <Activity className="w-5 h-5 text-gray-500" />
            Recent Notifications
          </h3>
          <Link to="/app/alerts" className="text-green-600 hover:text-green-700 text-sm font-medium">
            View All
          </Link>
        </div>

        {recentNotifications.length === 0 ? (
          <div className="text-center py-8 text-gray-500">
            <Bell className="w-12 h-12 mx-auto mb-3 text-gray-300" />
            <p>No notifications yet</p>
            <p className="text-sm mt-1">Create your first alert to get started</p>
          </div>
        ) : (
          <div className="space-y-3">
            {recentNotifications.map((notif) => (
              <div key={notif.id} className="flex items-center gap-4 p-3 rounded-lg bg-gray-50">
                <div className={`w-10 h-10 rounded-full flex items-center justify-center flex-shrink-0 ${
                  notif.status === 'sent' ? 'bg-green-100' : 'bg-red-100'
                }`}>
                  {notif.status === 'sent' ? (
                    <CheckCircle className="w-5 h-5 text-green-600" />
                  ) : (
                    <AlertTriangle className="w-5 h-5 text-red-600" />
                  )}
                </div>
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium text-gray-900 capitalize">
                    {notif.notification_type.replace('_', ' ')}
                  </p>
                  <p className="text-xs text-gray-500">
                    via {notif.channel} • {new Date(notif.sent_at).toLocaleDateString()}
                  </p>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default Dashboard;
