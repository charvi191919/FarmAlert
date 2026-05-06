import axios from 'axios';

const API_URL = process.env.REACT_APP_API_URL || '/api';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export const authAPI = {
  login: (phone, password) => api.post('/auth/login', { phone, password }),
  register: (data) => api.post('/auth/register', data),
  getProfile: () => api.get('/auth/profile'),
  updateProfile: (data) => api.put('/auth/profile', data),
};

export const alertAPI = {
  getAll: (status = 'all') => api.get(`/alerts/?status=${status}`),
  getById: (id) => api.get(`/alerts/${id}`),
  create: (data) => api.post('/alerts/', data),
  update: (id, data) => api.put(`/alerts/${id}`, data),
  delete: (id) => api.delete(`/alerts/${id}`),
  pause: (id) => api.post(`/alerts/${id}/pause`),
  resume: (id) => api.post(`/alerts/${id}/resume`),
  getStats: () => api.get('/alerts/stats'),
};

export const priceAPI = {
  getCrops: () => api.get('/prices/crops'),
  getStates: () => api.get('/prices/states'),
  getMandis: (state) => api.get('/prices/mandis', { params: { state } }),
  getCurrentPrices: (params) => api.get('/prices/current', { params }),
  getTrends: (crop, mandi, days = 30) => api.get('/prices/trends', { params: { crop, mandi, days } }),
};

export const dashboardAPI = {
  getSummary: () => api.get('/dashboard/summary'),
  getActivity: (days = 30) => api.get(`/dashboard/activity?days=${days}`),
};

export const notificationAPI = {
  getHistory: (page = 1) => api.get(`/notifications/history?page=${page}`),
  sendTest: (channel) => api.post('/notifications/test', { channel }),
};

export default api;
