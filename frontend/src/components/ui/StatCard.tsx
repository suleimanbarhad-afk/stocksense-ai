import { ReactNode } from 'react';
import clsx from 'clsx';

interface Props {
  label: string;
  value: string | number;
  subtitle?: string;
  icon?: ReactNode;
  trend?: 'up' | 'down' | 'neutral';
}

export function StatCard({ label, value, subtitle, icon, trend }: Props) {
  const trendColor = trend === 'up' ? 'text-success' : trend === 'down' ? 'text-danger' : 'text-white';
  return (
    <div className="bg-surface-dark border border-border-dark rounded-xl p-5">
      <div className="flex items-start justify-between mb-3">
        <span className="text-xs font-medium text-text-muted uppercase tracking-wide">{label}</span>
        {icon && <span className="text-text-muted">{icon}</span>}
      </div>
      <div className={clsx('text-2xl font-bold', trendColor)}>{value}</div>
      {subtitle && <p className="text-xs text-text-muted mt-1">{subtitle}</p>}
    </div>
  );
}