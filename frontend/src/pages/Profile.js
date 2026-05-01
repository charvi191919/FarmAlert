import React, { useState } from 'react';
import { useAuth } from '../contexts/AuthContext';
import {
  User, Phone, Mail, MapPin, Save, Check,
  Bell, Lock, Shield
} from 'lucide-react';
import toast from 'react-hot-toast';

const Profile = () => {
  const { user, updateProfile } = useAuth();
  const [loading, setLoading] = useState(false);
  const [formData, setFormData] = useState({
    full_name: user?.full_name || '',
    email: user?.email || '',
    state: user?.state || '',
    district: user?.district || '',
  });

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      await updateProfile(formData);
      toast.success('Profile updated successfully!');
    } catch (error) {
      toast.error(error.response?.data?.error || 'Failed to update profile');
    } finally {
      setLoading(false);
    }
  };

  const STATES = [
    'Andhra Pradesh', 'Bihar', 'Chhattisgarh', 'Gujarat', 'Haryana',
    'Karnataka', 'Madhya Pradesh', 'Maharashtra', 'Odisha', 'Punjab',
    'Rajasthan', 'Tamil Nadu', 'Telangana', 'Uttar Pradesh', 'West Bengal'
  ];

  return (
    <div className="max-w-2xl mx-auto space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">My Profile</h1>
        <p className="text-gray-600 mt-1">Manage your account settings</p>
      </div>

      {/* Profile Card */}
      <div className="card">
        <div className="flex items-center gap-4 mb-6">
          <div className="w-20 h-20 bg-green-100 rounded-full flex items-center justify-center">
            <User className="w-10 h-10 text-green-700" />
          </div>
          <div>
            <h2 className="text-xl font-bold text-gray-900">{user?.full_name}</h2>
            <p className="text-gray-500">{user?.phone}</p>
            <div className="flex items-center gap-2 mt-1">
              <span className="badge badge-active flex items-center gap-1">
                <Shield className="w-3 h-3" />
                Active
              </span>
              <span className="text-sm text-gray-500">
                Member since {new Date(user?.created_at).toLocaleDateString('en-IN')}
              </span>
            </div>
          </div>
        </div>

        <form onSubmit={handleSubmit} className="space-y-5">
          <div>
            <label className="label flex items-center gap-2">
              <User className="w-4 h-4 text-gray-400" />
              Full Name
            </label>
            <input
              type="text"
              name="full_name"
              value={formData.full_name}
              onChange={handleChange}
              className="input-field"
              required
            />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="label flex items-center gap-2">
                <Phone className="w-4 h-4 text-gray-400" />
                Phone
              </label>
              <input
                type="tel"
                value={user?.phone}
                disabled
                className="input-field bg-gray-100 cursor-not-allowed"
              />
              <p className="text-xs text-gray-500 mt-1">Phone cannot be changed</p>
            </div>
            <div>
              <label className="label flex items-center gap-2">
                <Mail className="w-4 h-4 text-gray-400" />
                Email
              </label>
              <input
                type="email"
                name="email"
                value={formData.email}
                onChange={handleChange}
                placeholder="Add email for notifications"
                className="input-field"
              />
            </div>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="label flex items-center gap-2">
                <MapPin className="w-4 h-4 text-gray-400" />
                State
              </label>
              <select
                name="state"
                value={formData.state}
                onChange={handleChange}
                className="input-field"
                required
              >
                <option value="">Select State</option>
                {STATES.map(state => (
                  <option key={state} value={state}>{state}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="label flex items-center gap-2">
                <MapPin className="w-4 h-4 text-gray-400" />
                District
              </label>
              <input
                type="text"
                name="district"
                value={formData.district}
                onChange={handleChange}
                placeholder="Your district"
                className="input-field"
                required
              />
            </div>
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full btn-primary py-3 flex items-center justify-center gap-2 disabled:opacity-50"
          >
            {loading ? (
              <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
            ) : (
              <>
                <Save className="w-5 h-5" />
                Save Changes
              </>
            )}
          </button>
        </form>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-3 gap-4">
        <div className="stat-card text-center">
          <Bell className="w-8 h-8 text-green-600 mx-auto mb-2" />
          <div className="stat-value">{user?.alert_count || 0}</div>
          <div className="stat-label">Total Alerts</div>
        </div>
        <div className="stat-card text-center">
          <Check className="w-8 h-8 text-blue-600 mx-auto mb-2" />
          <div className="stat-value">--</div>
          <div className="stat-label">Triggered</div>
        </div>
        <div className="stat-card text-center">
          <Lock className="w-8 h-8 text-amber-600 mx-auto mb-2" />
          <div className="stat-value">Free</div>
          <div className="stat-label">Plan</div>
        </div>
      </div>
    </div>
  );
};

export default Profile;
