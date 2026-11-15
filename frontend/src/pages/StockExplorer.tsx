import { useEffect, useState } from 'react';
import { Card } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Spinner } from '../components/ui/Spinner';
import { Badge } from '../components/ui/Badge';
import { CandlestickChart } from '../components/charts/CandlestickChart';
import { useToast } from '../components/ui/Toast';
import { listStocks, getHistory, ingestStock } from '../api/endpoints';
import type { Stock, PriceBar } from '../types';

export function StockExplorer() {
  const [stocks, setStocks] = useState<Stock[]>([]);
  const [selected, setSelected] = useState<string>('AAPL');
  const [history, setHistory] = useState<PriceBar[]>([]);
  const [loading, setLoading] = useState(false);
  const [newSymbol, setNewSymbol] = useState('');
  const { toast } = useToast();

  useEffect(() => {
    listStocks().then(setStocks).catch(console.error);
  }, []);

  useEffect(() => {
    if (!selected) return;
    setLoading(true);
    getHistory(selected, 250)
      .then(setHistory)
      .catch((e) => toast('error', `Failed to load ${selected}: ${e.message}`))
      .finally(() => setLoading(false));
  }, [selected, toast]);

  const handleIngest = async () => {
    if (!newSymbol.trim()) return;
    try {
      const result = await ingestStock(newSymbol.trim().toUpperCase());
      toast('success', `${result.symbol}: ${result.inserted} bars ingested`);
      setNewSymbol('');
      const updated = await listStocks();
      setStocks(updated);
      setSelected(result.symbol);
    } catch (e: any) {
      toast('error', e.message || 'Ingest failed');
    }
  };

  return (
    <div className="p-6 space-y-6">
      <Card title="Add New Stock" subtitle="Fetch 5 years of OHLCV from Yahoo Finance">
        <div className="flex gap-3">
          <input
            type="text"
            value={newSymbol}
            onChange={(e) => setNewSymbol(e.target.value)}
            placeholder="e.g. AAPL, MSFT, NVDA"
            className="flex-1 px-4 py-2 bg-background-dark border border-border-dark rounded-lg text-white placeholder-text-muted focus:outline-none focus:border-primary"
          />
          <Button onClick={handleIngest}>Ingest</Button>
        </div>
      </Card>

      <div className="flex gap-2 flex-wrap">
        {stocks.map((s) => (
          <button
            key={s.id}
            onClick={() => setSelected(s.symbol)}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
              selected === s.symbol
                ? 'bg-primary text-white'
                : 'bg-surface-dark text-text-muted hover:text-white border border-border-dark'
            }`}
          >
            {s.symbol}
          </button>
        ))}
      </div>

      <Card
        title={`${selected} — Candlestick`}
        subtitle={`${history.length} bars loaded`}
        action={<Badge variant="info">Daily</Badge>}
      >
        {loading ? (
          <div className="flex justify-center py-20"><Spinner size="lg" /></div>
        ) : history.length > 0 ? (
          <CandlestickChart data={history} height={450} />
        ) : (
          <div className="text-center text-text-muted py-8">No data for {selected}. Ingest it above.</div>
        )}
      </Card>
    </div>
  );
}