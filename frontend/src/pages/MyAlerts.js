import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { alertAPI } from '../services/api';
import {
  Plus, Bell, Pause, Play, Trash2, Edit3, CheckCircle,
  Clock, AlertTriangle, TrendingUp, ChevronDown, Filter
} from 'lucide-react';
import toast from 'react-hot-toast';

const MyAlerts = () => {
  const [alerts, setAlerts] = useState([]);
  const [filteredAlerts, setFilteredAlerts] = useState([]);
  const [statusFilter, setStatusFilter] = useState('all');
  const [loading, setLoading] = useState(true);
  const [deleteConfirm, setDeleteConfirm] = useState(null);

  useEffect(() => {
    fetchAlerts();
  }, []);

  useEffect(() => {
    if (statusFilter === 'all') {
      setFilteredAlerts(alerts);
    } else {
      setFilteredAlerts(alerts.filter(a => a.status === statusFilter));
    }
  }, [alerts, statusFilter]);

  const fetchAlerts = async () => {
    try {
      const res = await alertAPI.getAll();
      setAlerts(res.data.alerts);
    } catch (error) {
      toast.error('Failed to load alerts');
    } finally {
      setLoading(false);
    }
  };

  const handlePause = async (id) => {
    try {
      await alertAPI.pause(id);
      toast.success('Alert paused');
      fetchAlerts();
    } catch (error) {
      toast.error('Failed to pause alert');
    }
  };

  const handleResume = async (id) => {
    try {
      await alertAPI.resume(id);
      toast.success('Alert resumed');
      fetchAlerts();
    } catch (error) {
      toast.error('Failed to resume alert');
    }
  };

  const handleDelete = async (id) => {
    try {
      await alertAPI.delete(id);
      toast.success('Alert deleted');
      setDeleteConfirm(null);
      fetchAlerts();
    } catch (error) {
      toast.error('Failed to delete alert');
    }
  };

  const getStatusBadge = (status) => {
    const configs = {
      active: { class: 'badge-active', icon: Bell, text: 'Active' },
      triggered: { class: 'badge-triggered', icon: CheckCircle, text: 'Triggered' },
      expired: { class: 'badge-expired', icon: Clock, text: 'Expired' },
      paused: { class: 'badge-paused', icon: Pause, text: 'Paused' },
    };
    return configs[status] || configs.active;
  };

  const getStatusIcon = (status) => {
    const icons = {
      active: Bell,
      triggered: CheckCircle,
      expired: Clock,
      paused: Pause,
    };
    return icons[status] || Bell;
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-green-600"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">My Alerts</h1>
          <p className="text-gray-600 mt-1">Manage your crop price alerts</p>
        </div>
        <Link to="/app/alerts/new" className="btn-primary inline-flex items-center gap-2 self-start">
          <Plus className="w-5 h-5" />
          New Alert
        </Link>
      </div>

      {/* Filters */}
      <div className="flex items-center gap-3">
        <Filter className="w-5 h-5 text-gray-400" />
        <div className="flex gap-2">
          {['all', 'active', 'triggered', 'expired', 'paused'].map((status) => (
            <button
              key={status}
              onClick={() => setStatusFilter(status)}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                statusFilter === status
                  ? 'bg-green-100 text-green-800'
                  : 'bg-white text-gray-600 hover:bg-gray-50 border border-gray-200'
              }`}
            >
              {status.charAt(0).toUpperCase() + status.slice(1)}
            </button>
          ))}
        </div>
      </div>

      {/* Alerts List */}
      {filteredAlerts.length === 0 ? (
        <div className="card text-center py-16">
          <Bell className="w-16 h-16 mx-auto mb-4 text-gray-300" />
          <h3 className="text-lg font-semibold text-gray-900 mb-2">No alerts found</h3>
          <p className="text-gray-600 mb-6">
            {statusFilter === 'all' 
              ? "You haven't created any alerts yet." 
              : `No ${statusFilter} alerts.`}
          </p>
          <Link to="/app/alerts/new" className="btn-primary inline-flex items-center gap-2">
            <Plus className="w-5 h-5" />
            Create Your First Alert
          </Link>
        </div>
      ) : (
        <div className="space-y-4">
          {filteredAlerts.map((alert) => {
            const StatusIcon = getStatusIcon(alert.status);
            const statusConfig = getStatusBadge(alert.status);

            return (
              <div key={alert.id} className="card hover:shadow-md transition-shadow">
                <div className="flex items-start justify-between gap-4">
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-3 mb-2">
                      <h3 className="text-lg font-semibold text-gray-900">{alert.crop_name}</h3>
                      <span className={`badge ${statusConfig.class} flex items-center gap-1`}>
                        <StatusIcon className="w-3 h-3" />
                        {statusConfig.text}
                      </span>
                    </div>
                    <p className="text-gray-600 text-sm mb-3">
                      {alert.mandi_name}, {alert.state}
                    </p>

                    <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
                      <div>
                        <p className="text-xs text-gray-500">Target Price</p>
                        <p className="font-semibold text-gray-900">₹{alert.target_price}</p>
                      </div>
                      <div>
                        <p className="text-xs text-gray-500">Highest Seen</p>
                        <p className="font-semibold text-gray-900">
                          ₹{alert.highest_price_seen || '-'}
                        </p>
                      </div>
                      <div>
                        <p className="text-xs text-gray-500">Deadline</p>
                        <p className="font-semibold text-gray-900">
                          {new Date(alert.deadline_date).toLocaleDateString('en-IN')}
                        </p>
                      </div>
                      <div>
                        <p className="text-xs text-gray-500">Notification</p>
                        <p className="font-semibold text-gray-900 capitalize">
                          {alert.notification_method}
                        </p>
                      </div>
                    </div>

                    {alert.status === 'active' && alert.days_remaining <= 3 && (
                      <div className="mt-3 flex items-center gap-2 text-amber-600 text-sm">
                        <AlertTriangle className="w-4 h-4" />
                        Expires in {alert.days_remaining} day{alert.days_remaining !== 1 ? 's' : ''}
                      </div>
                    )}
                  </div>

                  {/* Actions */}
                  <div className="flex flex-col gap-2">
                    {alert.status === 'active' && (
                      <button
                        onClick={() => handlePause(alert.id)}
                        className="p-2 text-gray-400 hover:text-amber-600 hover:bg-amber-50 rounded-lg transition-colors"
                        title="Pause"
                      >
                        <Pause className="w-5 h-5" />
                      </button>
                    )}
                    {alert.status === 'paused' && (
                      <button
                        onClick={() => handleResume(alert.id)}
                        className="p-2 text-gray-400 hover:text-green-600 hover:bg-green-50 rounded-lg transition-colors"
                        title="Resume"
                      >
                        <Play className="w-5 h-5" />
                      </button>
                    )}
                    <button
                      onClick={() => setDeleteConfirm(alert.id)}
                      className="p-2 text-gray-400 hover:text-red-600 hover:bg-red-50 rounded-lg transition-colors"
                      title="Delete"
                    >
                      <Trash2 className="w-5 h-5" />
                    </button>
                  </div>
                </div>

                {/* Delete Confirmation */}
                {deleteConfirm === alert.id && (
                  <div className="mt-4 p-4 bg-red-50 border border-red-200 rounded-lg">
                    <p className="text-sm text-red-800 mb-3">
                      Are you sure you want to delete this alert? This action cannot be undone.
                    </p>
                    <div className="flex gap-3">
                      <button
                        onClick={() => setDeleteConfirm(null)}
                        className="px-4 py-2 text-sm font-medium text-gray-600 hover:text-gray-800"
                      >
                        Cancel
                      </button>
                      <button
                        onClick={() => handleDelete(alert.id)}
                        className="px-4 py-2 text-sm font-medium bg-red-600 text-white rounded-lg hover:bg-red-700"
                      >
                        Delete Alert
                      </button>
                    </div>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};

export default MyAlerts;
