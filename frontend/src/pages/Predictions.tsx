import { useEffect, useState } from 'react';
import { Card } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { StatCard } from '../components/ui/StatCard';
import { EmptyState } from '../components/ui/EmptyState';
import { useToast } from '../components/ui/Toast';
import { getFeatures, listModels } from '../api/endpoints';
import type { FeatureResponse } from '../types';
import { Sparkles, Activity } from 'lucide-react';

export function Predictions() {
  const [models, setModels] = useState<string[]>([]);
  const [symbol, setSymbol] = useState('AAPL');
  const [modelType, setModelType] = useState('linear_regression');
  const [features, setFeatures] = useState<FeatureResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const { toast } = useToast();

  useEffect(() => {
    listModels().then((m) => { setModels(m); if (m.length > 0) setModelType(m[0]); }).catch(console.error);
  }, []);

  const handlePredict = async () => {
    setLoading(true);
    try {
      const f = await getFeatures(symbol.toUpperCase(), 5);
      setFeatures(f);
      toast('success', `Loaded features for ${symbol.toUpperCase()}`);
    } catch (e: any) {
      toast('error', e.message || 'Failed to load features');
    } finally {
      setLoading(false);
    }
  };

  const latest = features?.rows[features.rows.length - 1];

  return (
    <div className="p-6 space-y-6">
      <Card title="Generate Prediction" subtitle="Pick a stock + model to see forecasts">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-3">
          <input value={symbol} onChange={(e) => setSymbol(e.target.value.toUpperCase())} placeholder="Symbol"
            className="px-4 py-2 bg-background-dark border border-border-dark rounded-lg text-white" />
          <select value={modelType} onChange={(e) => setModelType(e.target.value)}
            className="px-4 py-2 bg-background-dark border border-border-dark rounded-lg text-white">
            {models.map((m) => <option key={m} value={m}>{m}</option>)}
          </select>
          <Button onClick={handlePredict} loading={loading}>Generate</Button>
        </div>
      </Card>

      {!features ? (
        <Card><EmptyState icon={<Sparkles className="w-8 h-8" />} title="No prediction yet" description="Enter a symbol and click Generate." /></Card>
      ) : (
        <>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <StatCard label="Symbol" value={features.symbol} icon={<Activity className="w-5 h-5" />} />
            <StatCard label="Features" value={features.num_features} subtitle={features.version} />
            <StatCard label="RSI (14)" value={latest?.rsi_14 != null ? Number(latest.rsi_14).toFixed(1) : '—'} />
            <StatCard label="MACD" value={latest?.macd != null ? Number(latest.macd).toFixed(3) : '—'} />
          </div>
        </>
      )}
    </div>
  );
}

