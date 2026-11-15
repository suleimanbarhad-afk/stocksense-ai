import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: { 'Content-Type': 'application/json' },
  timeout: 180000, // 3 min — LSTM training can be slow
});

api.interceptors.response.use(
  (res) => res,
  (err) => {
    const message = err.response?.data?.error?.message
      || err.response?.data?.detail
      || err.message
      || 'Request failed';
    return Promise.reject(new Error(message));
  }
);

export { API_BASE_URL };