import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { alertAPI, priceAPI } from '../services/api';
import {
  ArrowLeft, Sprout, MapPin, IndianRupee, Calendar,
  Bell, Mail, Smartphone, Check, AlertTriangle
} from 'lucide-react';
import toast from 'react-hot-toast';

const CreateAlert = () => {
  const navigate = useNavigate();
  const [step, setStep] = useState(1);
  const [loading, setLoading] = useState(false);
  const [crops, setCrops] = useState([]);
  const [states, setStates] = useState([]);
  const [mandis, setMandis] = useState([]);
  const [pricePreview, setPricePreview] = useState(null);

  const [formData, setFormData] = useState({
    crop_name: '',
    state: '',
    mandi_name: '',
    target_price: '',
    deadline_date: '',
    notification_method: 'sms'
  });

  useEffect(() => {
    fetchOptions();
  }, []);

  useEffect(() => {
    if (formData.state) {
      fetchMandis(formData.state);
    }
  }, [formData.state]);

  useEffect(() => {
    if (formData.crop_name && formData.mandi_name) {
      fetchPricePreview();
    }
  }, [formData.crop_name, formData.mandi_name]);

  const fetchOptions = async () => {
    try {
      const [cropsRes, statesRes] = await Promise.all([
        priceAPI.getCrops(),
        priceAPI.getStates()
      ]);
      setCrops(cropsRes.data.crops);
      setStates(statesRes.data.states);
    } catch (error) {
      toast.error('Failed to load options');
    }
  };

  const fetchMandis = async (state) => {
    try {
      const res = await priceAPI.getMandis(state);
      setMandis(res.data.mandis);
    } catch (error) {
      toast.error('Failed to load mandis');
    }
  };

  const fetchPricePreview = async () => {
    try {
      const res = await priceAPI.getCurrentPrices({
        crop: formData.crop_name,
        state: formData.state,
        mandi: formData.mandi_name
      });
      if (res.data.prices && res.data.prices.length > 0) {
        setPricePreview(res.data.prices[0]);
      }
    } catch (error) {
      console.error('Price preview error:', error);
    }
  };

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      await alertAPI.create(formData);
      toast.success('Alert created successfully!');
      navigate('/app/alerts');
    } catch (error) {
      toast.error(error.response?.data?.error || 'Failed to create alert');
    } finally {
      setLoading(false);
    }
  };

  const getMinDate = () => {
    const tomorrow = new Date();
    tomorrow.setDate(tomorrow.getDate() + 1);
    return tomorrow.toISOString().split('T')[0];
  };

  const getMaxDate = () => {
    const maxDate = new Date();
    maxDate.setDate(maxDate.getDate() + 90);
    return maxDate.toISOString().split('T')[0];
  };

  const steps = [
    { number: 1, title: 'Select Crop & Market', icon: Sprout },
    { number: 2, title: 'Set Price & Deadline', icon: IndianRupee },
    { number: 3, title: 'Confirm & Create', icon: Check },
  ];

  return (
    <div className="max-w-2xl mx-auto">
      {/* Header */}
      <button
        onClick={() => navigate('/app/alerts')}
        className="inline-flex items-center gap-2 text-gray-600 hover:text-gray-900 mb-6"
      >
        <ArrowLeft className="w-4 h-4" />
        Back to Alerts
      </button>

      <h1 className="text-2xl font-bold text-gray-900 mb-2">Create Price Alert</h1>
      <p className="text-gray-600 mb-8">Set up a new alert to monitor crop prices</p>

      {/* Progress Steps */}
      <div className="flex items-center gap-2 mb-8">
        {steps.map((s, index) => {
          const Icon = s.icon;
          const isActive = step >= s.number;
          const isCurrent = step === s.number;
          return (
            <React.Fragment key={s.number}>
              <div className={`flex items-center gap-2 px-4 py-2 rounded-lg ${
                isCurrent ? 'bg-green-100 text-green-800' :
                isActive ? 'text-green-600' : 'text-gray-400'
              }`}>
                <div className={`w-6 h-6 rounded-full flex items-center justify-center text-xs font-bold ${
                  isCurrent ? 'bg-green-600 text-white' :
                  isActive ? 'bg-green-200 text-green-700' : 'bg-gray-200 text-gray-500'
                }`}>
                  {s.number}
                </div>
                <span className="text-sm font-medium hidden sm:block">{s.title}</span>
              </div>
              {index < steps.length - 1 && (
                <div className={`flex-1 h-0.5 ${isActive ? 'bg-green-300' : 'bg-gray-200'}`} />
              )}
            </React.Fragment>
          );
        })}
      </div>

      <form onSubmit={handleSubmit} className="space-y-6">
        {/* Step 1: Crop & Market */}
        {step === 1 && (
          <div className="space-y-6">
            <div className="card">
              <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
                <Sprout className="w-5 h-5 text-green-600" />
                Select Crop
              </h3>
              <select
                name="crop_name"
                value={formData.crop_name}
                onChange={handleChange}
                className="input-field"
                required
              >
                <option value="">Choose a crop...</option>
                {crops.map(crop => (
                  <option key={crop} value={crop}>{crop}</option>
                ))}
              </select>
            </div>

            <div className="card">
              <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
                <MapPin className="w-5 h-5 text-blue-600" />
                Select Market Location
              </h3>
              <div className="space-y-4">
                <div>
                  <label className="label">State</label>
                  <select
                    name="state"
                    value={formData.state}
                    onChange={handleChange}
                    className="input-field"
                    required
                  >
                    <option value="">Select State...</option>
                    {states.map(state => (
                      <option key={state} value={state}>{state}</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="label">Mandi (Market)</label>
                  <select
                    name="mandi_name"
                    value={formData.mandi_name}
                    onChange={handleChange}
                    className="input-field"
                    required
                    disabled={!formData.state}
                  >
                    <option value="">Select Mandi...</option>
                    {mandis.map(mandi => (
                      <option key={mandi} value={mandi}>{mandi}</option>
                    ))}
                  </select>
                </div>
              </div>
            </div>

            <button
              type="button"
              onClick={() => setStep(2)}
              disabled={!formData.crop_name || !formData.state || !formData.mandi_name}
              className="w-full btn-primary py-3 disabled:opacity-50"
            >
              Continue
            </button>
          </div>
        )}

        {/* Step 2: Price & Deadline */}
        {step === 2 && (
          <div className="space-y-6">
            {/* Price Preview */}
            {pricePreview && (
              <div className="bg-blue-50 border border-blue-200 rounded-xl p-4">
                <h4 className="text-sm font-medium text-blue-900 mb-2">Current Market Price</h4>
                <div className="grid grid-cols-3 gap-4">
                  <div>
                    <p className="text-xs text-blue-600">Min</p>
                    <p className="font-bold text-blue-900">₹{pricePreview.min_price}</p>
                  </div>
                  <div>
                    <p className="text-xs text-blue-600">Modal</p>
                    <p className="font-bold text-blue-900">₹{pricePreview.modal_price}</p>
                  </div>
                  <div>
                    <p className="text-xs text-blue-600">Max</p>
                    <p className="font-bold text-blue-900">₹{pricePreview.max_price}</p>
                  </div>
                </div>
              </div>
            )}

            <div className="card">
              <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
                <IndianRupee className="w-5 h-5 text-amber-600" />
                Target Price (per Quintal)
              </h3>
              <div className="relative">
                <span className="absolute left-4 top-1/2 -translate-y-1/2 text-gray-500 font-medium">₹</span>
                <input
                  type="number"
                  name="target_price"
                  value={formData.target_price}
                  onChange={handleChange}
                  placeholder="Enter target price"
                  className="input-field pl-10"
                  min="1"
                  required
                />
              </div>
              <p className="text-sm text-gray-500 mt-2">
                Set a realistic target based on current market trends
              </p>
            </div>

            <div className="card">
              <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
                <Calendar className="w-5 h-5 text-purple-600" />
                Monitoring Deadline
              </h3>
              <input
                type="date"
                name="deadline_date"
                value={formData.deadline_date}
                onChange={handleChange}
                className="input-field"
                min={getMinDate()}
                max={getMaxDate()}
                required
              />
              <p className="text-sm text-gray-500 mt-2">
                We'll monitor prices until this date (max 90 days)
              </p>
            </div>

            <div className="card">
              <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
                <Bell className="w-5 h-5 text-red-600" />
                Notification Method
              </h3>
              <div className="grid grid-cols-3 gap-3">
                {[
                  { value: 'sms', label: 'SMS', icon: Smartphone },
                  { value: 'email', label: 'Email', icon: Mail },
                  { value: 'both', label: 'Both', icon: Bell },
                ].map((method) => {
                  const Icon = method.icon;
                  return (
                    <button
                      key={method.value}
                      type="button"
                      onClick={() => setFormData({ ...formData, notification_method: method.value })}
                      className={`p-4 rounded-xl border-2 transition-all ${
                        formData.notification_method === method.value
                          ? 'border-green-500 bg-green-50'
                          : 'border-gray-200 hover:border-gray-300'
                      }`}
                    >
                      <Icon className={`w-6 h-6 mx-auto mb-2 ${
                        formData.notification_method === method.value ? 'text-green-600' : 'text-gray-400'
                      }`} />
                      <span className={`text-sm font-medium ${
                        formData.notification_method === method.value ? 'text-green-800' : 'text-gray-600'
                      }`}>
                        {method.label}
                      </span>
                    </button>
                  );
                })}
              </div>
            </div>

            <div className="flex gap-3">
              <button
                type="button"
                onClick={() => setStep(1)}
                className="flex-1 btn-secondary"
              >
                Back
              </button>
              <button
                type="button"
                onClick={() => setStep(3)}
                disabled={!formData.target_price || !formData.deadline_date}
                className="flex-1 btn-primary disabled:opacity-50"
              >
                Review
              </button>
            </div>
          </div>
        )}

        {/* Step 3: Confirm */}
        {step === 3 && (
          <div className="space-y-6">
            <div className="card bg-green-50 border-green-200">
              <h3 className="text-lg font-semibold text-green-900 mb-4">Alert Summary</h3>
              <div className="space-y-3">
                <div className="flex justify-between py-2 border-b border-green-100">
                  <span className="text-green-700">Crop</span>
                  <span className="font-semibold text-green-900">{formData.crop_name}</span>
                </div>
                <div className="flex justify-between py-2 border-b border-green-100">
                  <span className="text-green-700">Market</span>
                  <span className="font-semibold text-green-900">{formData.mandi_name}, {formData.state}</span>
                </div>
                <div className="flex justify-between py-2 border-b border-green-100">
                  <span className="text-green-700">Target Price</span>
                  <span className="font-semibold text-green-900">₹{formData.target_price}/quintal</span>
                </div>
                <div className="flex justify-between py-2 border-b border-green-100">
                  <span className="text-green-700">Deadline</span>
                  <span className="font-semibold text-green-900">
                    {new Date(formData.deadline_date).toLocaleDateString('en-IN', { 
                      day: 'numeric', month: 'long', year: 'numeric' 
                    })}
                  </span>
                </div>
                <div className="flex justify-between py-2">
                  <span className="text-green-700">Notification</span>
                  <span className="font-semibold text-green-900 capitalize">{formData.notification_method}</span>
                </div>
              </div>
            </div>

            <div className="bg-amber-50 border border-amber-200 rounded-xl p-4 flex items-start gap-3">
              <AlertTriangle className="w-5 h-5 text-amber-600 flex-shrink-0 mt-0.5" />
              <div>
                <p className="text-sm text-amber-800">
                  We'll check prices every morning at 6:00 AM. You'll receive an instant notification when your target price is reached.
                </p>
              </div>
            </div>

            <div className="flex gap-3">
              <button
                type="button"
                onClick={() => setStep(2)}
                className="flex-1 btn-secondary"
              >
                Back
              </button>
              <button
                type="submit"
                disabled={loading}
                className="flex-1 btn-primary py-3 flex items-center justify-center gap-2 disabled:opacity-50"
              >
                {loading ? (
                  <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                ) : (
                  <>
                    <Check className="w-5 h-5" />
                    Create Alert
                  </>
                )}
              </button>
            </div>
          </div>
        )}
      </form>
    </div>
  );
};

export default CreateAlert;
