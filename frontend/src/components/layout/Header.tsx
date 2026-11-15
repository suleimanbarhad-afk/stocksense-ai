import { useTheme } from '../../context/ThemeContext';
import { Moon, Sun } from 'lucide-react';

interface Props {
  title: string;
  subtitle?: string;
}

export function Header({ title, subtitle }: Props) {
  const { theme, toggle } = useTheme();
  return (
    <header className="h-16 border-b border-border-dark bg-surface-dark px-6 flex items-center justify-between">
      <div>
        <h2 className="text-lg font-semibold text-white">{title}</h2>
        {subtitle && <p className="text-xs text-text-muted">{subtitle}</p>}
      </div>
      <button
        onClick={toggle}
        className="p-2 rounded-lg hover:bg-background-dark text-text-muted hover:text-white transition-colors"
        title={`Switch to ${theme === 'dark' ? 'light' : 'dark'} mode`}
      >
        {theme === 'dark' ? <Sun className="w-5 h-5" /> : <Moon className="w-5 h-5" />}
      </button>
    </header>
  );
}