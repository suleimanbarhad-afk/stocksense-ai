import { useEffect, useState } from 'react';
import { Card } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Badge } from '../components/ui/Badge';
import { Spinner } from '../components/ui/Spinner';
import { Table } from '../components/ui/Table';
import { useToast } from '../components/ui/Toast';
import { listModels, listExperiments, trainModel } from '../api/endpoints';
import type { Experiment } from '../types';
import { format } from 'date-fns';

export function ModelLaboratory() {
  const [models, setModels] = useState<string[]>([]);
  const [experiments, setExperiments] = useState<Experiment[]>([]);
  const [loading, setLoading] = useState(false);
  const [training, setTraining] = useState(false);
  const [symbol, setSymbol] = useState('AAPL');
  const [modelType, setModelType] = useState('linear_regression');
  const [horizon, setHorizon] = useState(1);
  const { toast } = useToast();

  const refresh = () => listExperiments().then(setExperiments).catch(console.error);

  useEffect(() => {
    setLoading(true);
    Promise.all([listModels(), listExperiments()])
      .then(([m, e]) => { setModels(m); setExperiments(e); })
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  const handleTrain = async () => {
    setTraining(true);
    try {
      const res = await trainModel(symbol.toUpperCase(), modelType, horizon);
      toast('success', `Trained ${modelType} on ${symbol} (RMSE ${res.metrics.rmse.toFixed(4)})`);
      await refresh();
    } catch (e: any) {
      toast('error', e.message || 'Training failed');
    } finally {
      setTraining(false);
    }
  };

  if (loading) return <div className="p-8 flex justify-center"><Spinner size="lg" /></div>;

  return (
    <div className="p-6 space-y-6">
      <Card title="Train New Model" subtitle="Fit a model and persist results to the database">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-3 mb-4">
          <input
            type="text"
            value={symbol}
            onChange={(e) => setSymbol(e.target.value.toUpperCase())}
            placeholder="Symbol"
            className="px-4 py-2 bg-background-dark border border-border-dark rounded-lg text-white"
          />
          <select
            value={modelType}
            onChange={(e) => setModelType(e.target.value)}
            className="px-4 py-2 bg-background-dark border border-border-dark rounded-lg text-white"
          >
            {models.map((m) => <option key={m} value={m}>{m}</option>)}
          </select>
          <select
            value={horizon}
            onChange={(e) => setHorizon(parseInt(e.target.value))}
            className="px-4 py-2 bg-background-dark border border-border-dark rounded-lg text-white"
          >
            {[1, 5, 10, 30].map((h) => <option key={h} value={h}>{h}-day horizon</option>)}
          </select>
          <Button onClick={handleTrain} loading={training}>Train Model</Button>
        </div>
        <p className="text-xs text-text-muted">Training LSTM/GRU takes 60-120 seconds. Linear models are instant.</p>
      </Card>

      <Card title="Past Experiments" subtitle={`${experiments.length} runs recorded`}>
        <Table
          columns={[
            { key: 'symbol', header: 'Symbol', render: (e) => <span className="text-white font-medium">{e.symbol}</span> },
            { key: 'model_type', header: 'Model', render: (e) => <span className="font-mono text-xs">{e.model_type}</span> },
            { key: 'horizon', header: 'Horizon', render: (e) => `${e.horizon}d`, align: 'right' },
            { key: 'rmse', header: 'RMSE', render: (e) => e.metrics.rmse.toFixed(4), align: 'right' },
            { key: 'r2', header: 'R²', render: (e) => (
              <Badge variant={e.metrics.r2 > 0 ? 'success' : 'danger'}>{e.metrics.r2.toFixed(3)}</Badge>
            ), align: 'right' },
            { key: 'dir', header: 'Direction', render: (e) => `${(e.metrics.directional_accuracy * 100).toFixed(1)}%`, align: 'right' },
            { key: 'time', header: 'Completed', render: (e) => e.completed_at ? format(new Date(e.completed_at), 'MMM d, HH:mm') : '—', align: 'right' },
          ]}
          rows={experiments}
          emptyMessage="No experiments yet. Train your first model above."
        />
      </Card>
    </div>
  );
}