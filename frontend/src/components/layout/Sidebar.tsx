import { NavLink } from 'react-router-dom';
import { Home, TrendingUp, Sparkles, FlaskConical, BarChart3, FileText, Settings } from 'lucide-react';
import clsx from 'clsx';

const links = [
  { to: '/', label: 'Overview', icon: Home },
  { to: '/explorer', label: 'Stock Explorer', icon: TrendingUp },
  { to: '/predictions', label: 'AI Predictions', icon: Sparkles },
  { to: '/models', label: 'Model Laboratory', icon: FlaskConical },
  { to: '/backtesting', label: 'Backtesting', icon: BarChart3 },
  { to: '/reports', label: 'Reports', icon: FileText },
  { to: '/settings', label: 'Settings', icon: Settings },
];

export function Sidebar() {
  return (
    <aside className="w-64 bg-surface-dark border-r border-border-dark flex flex-col">
      <div className="p-6 border-b border-border-dark">
        <h1 className="text-2xl font-bold text-white">
          StockSense <span className="text-primary">AI</span>
        </h1>
        <p className="text-xs text-text-muted mt-1">Prediction Platform</p>
      </div>
      <nav className="flex-1 p-3 space-y-1">
        {links.map(({ to, label, icon: Icon }) => (
          <NavLink
            key={to}
            to={to}
            end={to === '/'}
            className={({ isActive }) =>
              clsx(
                'flex items-center gap-3 px-3 py-2 rounded-lg text-sm transition-colors',
                isActive
                  ? 'bg-primary text-white'
                  : 'text-text-muted hover:bg-background-dark hover:text-white'
              )
            }
          >
            <Icon className="w-4 h-4" />
            {label}
          </NavLink>
        ))}
      </nav>
      <div className="p-4 text-xs text-text-muted border-t border-border-dark">
        v0.1.0 • Local
      </div>
    </aside>
  );
}