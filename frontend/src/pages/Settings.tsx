import { useTheme } from '../context/ThemeContext';
import { Card } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { API_BASE_URL } from '../api/client';
import { Moon, Sun, Globe } from 'lucide-react';

export function Settings() {
  const { theme, toggle } = useTheme();
  return (
    <div className="p-6 space-y-6">
      <Card title="Appearance" subtitle="Customize theme">
        <div className="flex items-center justify-between p-4 bg-background-dark rounded-lg">
          <div className="flex items-center gap-3">
            {theme === 'dark' ? <Moon className="w-5 h-5 text-primary" /> : <Sun className="w-5 h-5 text-warning" />}
            <div><div className="text-white">Theme</div><div className="text-xs text-text-muted">{theme}</div></div>
          </div>
          <Button variant="secondary" onClick={toggle}>Switch</Button>
        </div>
      </Card>
      <Card title="API" subtitle="Backend URL">
        <div className="flex items-center gap-3 p-4 bg-background-dark rounded-lg">
          <Globe className="w-5 h-5 text-primary" />
          <div className="text-white font-mono text-sm">{API_BASE_URL}</div>
        </div>
      </Card>
      <Card title="About" subtitle="StockSense AI v0.1.0">
        <p className="text-sm text-text-muted">
          Stock Market Prediction & Analytics Platform. 8 ML models, walk-forward validation, backtesting.
        </p>
      </Card>
    </div>
  );
}
