import React, { useState, useEffect } from 'react';
import { priceAPI } from '../services/api';
import {
  Search, TrendingUp, TrendingDown, Minus, MapPin,
  Sprout, Filter, ArrowUpDown, BarChart3
} from 'lucide-react';
import toast from 'react-hot-toast';

const PriceExplorer = () => {
  const [crops, setCrops] = useState([]);
  const [states, setStates] = useState([]);
  const [mandis, setMandis] = useState([]);
  const [prices, setPrices] = useState([]);
  const [loading, setLoading] = useState(false);
  const [filters, setFilters] = useState({
    crop: '',
    state: '',
    mandi: ''
  });

  useEffect(() => {
    fetchOptions();
  }, []);

  useEffect(() => {
    if (filters.state) {
      fetchMandis(filters.state);
    } else {
      setMandis([]);
    }
  }, [filters.state]);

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

  const handleSearch = async () => {
    setLoading(true);
    try {
      const res = await priceAPI.getCurrentPrices({
        crop: filters.crop,
        state: filters.state,
        mandi: filters.mandi
      });
      setPrices(res.data.prices);
      if (res.data.prices.length === 0) {
        toast('No prices found for selected criteria', { icon: '🔍' });
      }
    } catch (error) {
      toast.error('Failed to fetch prices');
    } finally {
      setLoading(false);
    }
  };

  const getTrendIcon = (min, max, modal) => {
    const avg = (min + max) / 2;
    if (modal > avg * 1.05) return <TrendingUp className="w-5 h-5 text-green-600" />;
    if (modal < avg * 0.95) return <TrendingDown className="w-5 h-5 text-red-600" />;
    return <Minus className="w-5 h-5 text-gray-400" />;
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Price Explorer</h1>
        <p className="text-gray-600 mt-1">Check current market prices across India</p>
      </div>

      {/* Filters */}
      <div className="card">
        <div className="flex items-center gap-2 mb-4">
          <Filter className="w-5 h-5 text-gray-500" />
          <h3 className="font-semibold text-gray-900">Search Filters</h3>
        </div>
        <div className="grid md:grid-cols-4 gap-4">
          <div>
            <label className="label">Crop</label>
            <select
              value={filters.crop}
              onChange={(e) => setFilters({ ...filters, crop: e.target.value })}
              className="input-field"
            >
              <option value="">All Crops</option>
              {crops.map(crop => (
                <option key={crop} value={crop}>{crop}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="label">State</label>
            <select
              value={filters.state}
              onChange={(e) => setFilters({ ...filters, state: e.target.value, mandi: '' })}
              className="input-field"
            >
              <option value="">All States</option>
              {states.map(state => (
                <option key={state} value={state}>{state}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="label">Mandi</label>
            <select
              value={filters.mandi}
              onChange={(e) => setFilters({ ...filters, mandi: e.target.value })}
              className="input-field"
              disabled={!filters.state}
            >
              <option value="">All Mandis</option>
              {mandis.map(mandi => (
                <option key={mandi} value={mandi}>{mandi}</option>
              ))}
            </select>
          </div>
          <div className="flex items-end">
            <button
              onClick={handleSearch}
              disabled={loading}
              className="w-full btn-primary py-3 flex items-center justify-center gap-2 disabled:opacity-50"
            >
              {loading ? (
                <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
              ) : (
                <>
                  <Search className="w-5 h-5" />
                  Search Prices
                </>
              )}
            </button>
          </div>
        </div>
      </div>

      {/* Results */}
      {prices.length > 0 && (
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="font-semibold text-gray-900">
              {prices.length} Result{prices.length !== 1 ? 's' : ''} Found
            </h3>
            <span className="text-sm text-gray-500">
              Data from Agmarknet (Govt. of India)
            </span>
          </div>

          <div className="grid gap-4">
            {prices.map((price, index) => (
              <div key={index} className="card hover:shadow-md transition-shadow">
                <div className="flex items-start justify-between gap-4">
                  <div className="flex-1">
                    <div className="flex items-center gap-3 mb-3">
                      <div className="w-10 h-10 bg-green-100 rounded-lg flex items-center justify-center">
                        <Sprout className="w-5 h-5 text-green-700" />
                      </div>
                      <div>
                        <h4 className="font-semibold text-gray-900">{price.crop_name}</h4>
                        <p className="text-sm text-gray-500 flex items-center gap-1">
                          <MapPin className="w-3 h-3" />
                          {price.mandi_name}, {price.state}
                        </p>
                      </div>
                    </div>

                    <div className="grid grid-cols-3 gap-4 mt-4">
                      <div className="bg-red-50 rounded-lg p-3">
                        <p className="text-xs text-red-600 mb-1">Min Price</p>
                        <p className="font-bold text-red-900">₹{price.min_price}</p>
                      </div>
                      <div className="bg-green-50 rounded-lg p-3">
                        <p className="text-xs text-green-600 mb-1">Modal Price</p>
                        <p className="font-bold text-green-900 text-lg">₹{price.modal_price}</p>
                      </div>
                      <div className="bg-blue-50 rounded-lg p-3">
                        <p className="text-xs text-blue-600 mb-1">Max Price</p>
                        <p className="font-bold text-blue-900">₹{price.max_price}</p>
                      </div>
                    </div>

                    <div className="flex items-center justify-between mt-4 pt-3 border-t border-gray-100">
                      <div className="flex items-center gap-2 text-sm text-gray-500">
                        <BarChart3 className="w-4 h-4" />
                        Arrival: {price.arrival_quantity} quintals
                      </div>
                      <div className="flex items-center gap-2">
                        {getTrendIcon(price.min_price, price.max_price, price.modal_price)}
                        <span className="text-sm text-gray-500">
                          {new Date(price.price_date).toLocaleDateString('en-IN')}
                        </span>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {prices.length === 0 && !loading && (
        <div className="card text-center py-16">
          <Search className="w-16 h-16 mx-auto mb-4 text-gray-300" />
          <h3 className="text-lg font-semibold text-gray-900 mb-2">Search for Prices</h3>
          <p className="text-gray-600">
            Select filters above and click Search to view current market prices
          </p>
        </div>
      )}
    </div>
  );
};

export default PriceExplorer;
