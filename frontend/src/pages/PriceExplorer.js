import React, { useState, useEffect } from 'react';
import { priceAPI } from '../services/api';
import {
  Search, TrendingUp, TrendingDown, Minus, MapPin,
  Sprout, Filter, BarChart3, RefreshCw, Wifi, Database, Clock
} from 'lucide-react';
import toast from 'react-hot-toast';

const PriceExplorer = () => {
  const [crops, setCrops] = useState([]);
  const [states, setStates] = useState([]);
  const [mandis, setMandis] = useState([]);
  const [prices, setPrices] = useState([]);
  const [priceMeta, setPriceMeta] = useState(null);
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
      const cropsRes = await priceAPI.getCrops();
      const statesRes = await priceAPI.getStates();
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

      setPrices(res.data.prices || []);
      setPriceMeta({
        source: res.data.source,
        usingSampleKey: res.data.using_sample_key,
        apiUpdatedAt: res.data.api_updated_at,
        total: res.data.total,
        note: res.data.note,
        liveError: res.data.live_error
      });

      if (!res.data.prices || res.data.prices.length === 0) {
        toast('No prices found for selected criteria', { icon: 'i' });
      }
    } catch (error) {
      toast.error('Failed to fetch prices');
    } finally {
      setLoading(false);
    }
  };

  const getTrendIcon = (min, max, modal) => {
    const avg = (Number(min) + Number(max)) / 2;
    if (modal > avg * 1.05) return <TrendingUp className="w-5 h-5 text-green-600" />;
    if (modal < avg * 0.95) return <TrendingDown className="w-5 h-5 text-red-600" />;
    return <Minus className="w-5 h-5 text-gray-400" />;
  };

  const formatPrice = (value) => {
    const amount = Number(value || 0);
    return new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
      maximumFractionDigits: 0
    }).format(amount);
  };

  const formatUpdatedAt = (value) => {
    if (!value) return null;
    const date = new Date(value);
    if (Number.isNaN(date.getTime())) return null;

    return date.toLocaleString('en-IN', {
      day: '2-digit',
      month: 'short',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const getSourceDetails = () => {
    if (!priceMeta) {
      return {
        icon: Wifi,
        label: 'Ready for live search',
        className: 'bg-gray-100 text-gray-700'
      };
    }

    if (priceMeta.source === 'agmarknet_live') {
      return {
        icon: Wifi,
        label: 'Live Agmarknet feed',
        className: 'bg-green-100 text-green-800'
      };
    }

    if (priceMeta.source === 'agmarknet_sample') {
      return {
        icon: Wifi,
        label: 'Live sample feed',
        className: 'bg-amber-100 text-amber-800'
      };
    }

    if (priceMeta.source === 'cache') {
      return {
        icon: Database,
        label: 'Cached fallback',
        className: 'bg-blue-100 text-blue-800'
      };
    }

    return {
      icon: Database,
      label: 'Data unavailable',
      className: 'bg-red-100 text-red-800'
    };
  };

  const sourceDetails = getSourceDetails();
  const SourceIcon = sourceDetails.icon;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Price Explorer</h1>
        <p className="text-gray-600 mt-1">Check current market prices across India</p>
      </div>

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
                  <RefreshCw className="w-5 h-5" />
                  Fetch Live Prices
                </>
              )}
            </button>
          </div>
        </div>
      </div>

      <div className="flex flex-wrap items-center gap-3 text-sm">
        <span className={`inline-flex items-center gap-2 rounded-lg px-3 py-2 font-medium ${sourceDetails.className}`}>
          <SourceIcon className="w-4 h-4" />
          {sourceDetails.label}
        </span>
        {formatUpdatedAt(priceMeta?.apiUpdatedAt) && (
          <span className="inline-flex items-center gap-2 text-gray-600">
            <Clock className="w-4 h-4" />
            Updated {formatUpdatedAt(priceMeta.apiUpdatedAt)}
          </span>
        )}
        {priceMeta?.total ? (
          <span className="text-gray-600">
            {priceMeta.total} matching live record{Number(priceMeta.total) === 1 ? '' : 's'}
          </span>
        ) : null}
      </div>

      {priceMeta?.note && (
        <div className="rounded-lg border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-800">
          {priceMeta.note}
        </div>
      )}

      {priceMeta?.liveError && (
        <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-800">
          {priceMeta.liveError}
        </div>
      )}

      {prices.length > 0 && (
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="font-semibold text-gray-900">
              {prices.length} Result{prices.length !== 1 ? 's' : ''} Found
            </h3>
            <span className="text-sm text-gray-500">
              Data from Agmarknet / data.gov.in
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
                        <p className="font-bold text-red-900">{formatPrice(price.min_price)}</p>
                      </div>
                      <div className="bg-green-50 rounded-lg p-3">
                        <p className="text-xs text-green-600 mb-1">Modal Price</p>
                        <p className="font-bold text-green-900 text-lg">{formatPrice(price.modal_price)}</p>
                      </div>
                      <div className="bg-blue-50 rounded-lg p-3">
                        <p className="text-xs text-blue-600 mb-1">Max Price</p>
                        <p className="font-bold text-blue-900">{formatPrice(price.max_price)}</p>
                      </div>
                    </div>

                    <div className="flex items-center justify-between mt-4 pt-3 border-t border-gray-100">
                      <div className="flex items-center gap-2 text-sm text-gray-500">
                        <BarChart3 className="w-4 h-4" />
                        Arrival: {Number(price.arrival_quantity) > 0 ? `${price.arrival_quantity} quintals` : 'Not reported'}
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
            Select filters above and click Fetch Live Prices to view current market prices
          </p>
        </div>
      )}
    </div>
  );
};

export default PriceExplorer;
