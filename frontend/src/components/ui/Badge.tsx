import { ReactNode } from 'react';
import clsx from 'clsx';

interface Props {
  variant?: 'default' | 'success' | 'danger' | 'warning' | 'info';
  children: ReactNode;
}

export function Badge({ variant = 'default', children }: Props) {
  const variants = {
    default: 'bg-slate-700 text-slate-300',
    success: 'bg-success/20 text-success',
    danger: 'bg-danger/20 text-danger',
    warning: 'bg-warning/20 text-warning',
    info: 'bg-primary/20 text-primary',
  };
  return (
    <span className={clsx('inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium', variants[variant])}>
      {children}
    </span>
  );
}