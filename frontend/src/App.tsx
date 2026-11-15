import { BrowserRouter, Routes, Route, Outlet, useLocation } from 'react-router-dom';
import { ThemeProvider } from './context/ThemeContext';
import { ToastProvider } from './components/ui/Toast';
import { Sidebar } from './components/layout/Sidebar';
import { Header } from './components/layout/Header';
import { Overview } from './pages/Overview';
import { StockExplorer } from './pages/StockExplorer';
import { ModelLaboratory } from './pages/ModelLaboratory';
import { Predictions } from './pages/Predictions';
import { Backtesting } from './pages/Backtesting';
import { Reports } from './pages/Reports';
import { Settings } from './pages/Settings';

function AppLayout() {
  const location = useLocation();
  const titleMap: Record<string, { title: string; subtitle?: string }> = {
    '/': { title: 'Overview', subtitle: 'Market summary and recent activity' },
    '/explorer': { title: 'Stock Explorer', subtitle: 'Search and analyze stocks' },
    '/predictions': { title: 'AI Predictions', subtitle: 'Model forecasts with intervals' },
    '/models': { title: 'Model Laboratory', subtitle: 'Train and compare models' },
    '/backtesting': { title: 'Backtesting', subtitle: 'Simulate trading strategies' },
    '/reports': { title: 'Reports', subtitle: 'Export results' },
    '/settings': { title: 'Settings', subtitle: 'Configuration' },
  };
  const meta = titleMap[location.pathname] || { title: 'StockSense AI' };

  return (
    <div className="flex min-h-screen bg-background-dark text-text-inverted">
      <Sidebar />
      <div className="flex-1 flex flex-col">
        <Header title={meta.title} subtitle={meta.subtitle} />
        <main className="flex-1 overflow-auto">
          <Outlet />
        </main>
      </div>
    </div>
  );
}

export default function App() {
  return (
    <ThemeProvider>
      <ToastProvider>
        <BrowserRouter>
          <Routes>
            <Route element={<AppLayout />}>
              <Route path="/" element={<Overview />} />
              <Route path="/explorer" element={<StockExplorer />} />
              <Route path="/predictions" element={<Predictions />} />
              <Route path="/models" element={<ModelLaboratory />} />
              <Route path="/backtesting" element={<Backtesting />} />
              <Route path="/reports" element={<Reports />} />
              <Route path="/settings" element={<Settings />} />
            </Route>
          </Routes>
        </BrowserRouter>
      </ToastProvider>
    </ThemeProvider>
  );
}
