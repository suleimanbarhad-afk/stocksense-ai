import { useEffect, useRef } from 'react';
import { createChart, ColorType } from 'lightweight-charts';
import type { PriceBar } from '../../types';

interface Props { data: PriceBar[]; height?: number; }

export function CandlestickChart({ data, height = 400 }: Props) {
  const chartRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!chartRef.current || data.length === 0) return;

    const chart = createChart(chartRef.current, {
      layout: {
        background: { type: ColorType.Solid, color: '#0f172a' },
        textColor: '#94a3b8',
      },
      grid: {
        vertLines: { color: '#1e293b' },
        horzLines: { color: '#1e293b' },
      },
      width: chartRef.current.clientWidth,
      height,
    });

    // @ts-ignore — v4 runtime API (types loaded from v5 by mistake)
    const candleSeries = chart.addCandlestickSeries({
      upColor: '#10b981',
      downColor: '#ef4444',
      borderUpColor: '#10b981',
      borderDownColor: '#ef4444',
      wickUpColor: '#10b981',
      wickDownColor: '#ef4444',
    });

    candleSeries.setData(
      data.map((bar) => ({
        time: bar.timestamp.split('T')[0] as any,
        open: bar.open,
        high: bar.high,
        low: bar.low,
        close: bar.close,
      }))
    );

    // @ts-ignore — v4 runtime API
    const volumeSeries = chart.addHistogramSeries({
      color: '#475569',
      priceFormat: { type: 'volume' },
      priceScaleId: '',
    });
    volumeSeries.priceScale().applyOptions({
      scaleMargins: { top: 0.8, bottom: 0 },
    });
    volumeSeries.setData(
      data.map((bar) => ({
        time: bar.timestamp.split('T')[0] as any,
        value: bar.volume,
      }))
    );

    chart.timeScale().fitContent();

    const handleResize = () => {
      if (chartRef.current) chart.applyOptions({ width: chartRef.current.clientWidth });
    };
    window.addEventListener('resize', handleResize);

    return () => {
      window.removeEventListener('resize', handleResize);
      chart.remove();
    };
  }, [data, height]);

  return <div ref={chartRef} className="w-full" />;
}
