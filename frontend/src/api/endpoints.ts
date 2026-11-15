import { api } from './client';
import type {
  Stock, PriceBar, Experiment, ExperimentDetail,
  BacktestSummary, BacktestDetail, FeatureResponse,
} from '../types';

// Stocks
export const listStocks = () =>
  api.get<Stock[]>('/stocks').then(r => r.data);

export const ingestStock = (symbol: string, period = '5y') =>
  api.post('/stocks/ingest', { symbol, period }).then(r => r.data);

export const getHistory = (symbol: string, limit = 200) =>
  api.get<PriceBar[]>(`/stocks/${symbol}/history`, { params: { limit } }).then(r => r.data);

export const getFeatures = (symbol: string, limit = 5) =>
  api.get<FeatureResponse>(`/stocks/${symbol}/features`, { params: { limit } }).then(r => r.data);

export const getStats = (symbol: string) =>
  api.get(`/stocks/${symbol}/stats`).then(r => r.data);

// Models / Experiments
export const listModels = () =>
  api.get<{ models: string[] }>('/models/available').then(r => r.data.models);

export const trainModel = (symbol: string, model_type: string, horizon = 1) =>
  api.post('/models/train', { symbol, model_type, horizon }).then(r => r.data);

export const listExperiments = () =>
  api.get<Experiment[]>('/models').then(r => r.data);

export const getExperiment = (id: string) =>
  api.get<ExperimentDetail>(`/models/${id}`).then(r => r.data);

// Walk-forward
export const runWalkForward = (symbol: string, model_type: string, n_folds = 5) =>
  api.post('/models/walk-forward', { symbol, model_type, horizon: 1, n_folds }).then(r => r.data);

// Backtests
export const listBacktests = () =>
  api.get<BacktestSummary[]>('/backtests').then(r => r.data);

export const getBacktest = (id: string) =>
  api.get<BacktestDetail>(`/backtests/${id}`).then(r => r.data);

export const runBacktest = (params: {
  symbol: string;
  model_type: string;
  horizon?: number;
  threshold?: number;
  transaction_cost_bps?: number;
  slippage_bps?: number;
  initial_capital?: number;
}) => api.post<BacktestDetail>('/backtests', params).then(r => r.data);