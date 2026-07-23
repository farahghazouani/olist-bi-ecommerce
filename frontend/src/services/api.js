// frontend/src/services/api.js
import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:8000/api',
  timeout: 120000, // , car le chatbot Ollama peut être lent
});

// KPI
export const getKpiSummary = () => api.get('/kpi/summary').then(res => res.data);
export const getRevenueByMonth = () => api.get('/kpi/revenue-by-month').then(res => res.data);
export const getTopCategories = (limit = 5) =>
  api.get('/kpi/top-categories', { params: { limit } }).then(res => res.data);

// Machine Learning
export const getForecast = () => api.get('/ml/forecast/next-week').then(res => res.data);
export const getClassification = () => api.get('/ml/classify/next-week').then(res => res.data);

// Chatbot
export const sendChatMessage = (message) =>
  api.post('/chat/message', { message }).then(res => res.data);

export default api;