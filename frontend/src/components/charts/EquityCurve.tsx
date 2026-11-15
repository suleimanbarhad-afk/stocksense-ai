import { AreaChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, ReferenceLine } from 'recharts';

interface Props { data: { date: string; equity: number }[]; initialCapital: number; height?: number; }

export function EquityCurve({ data, initialCapital, height = 300 }: Props) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <AreaChart data={data}>
        <defs>
          <linearGradient id="equityGradient" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#2563eb" stopOpacity={0.4} />
            <stop offset="100%" stopColor="#2563eb" stopOpacity={0} />
          </linearGradient>
        </defs>
        <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
        <XAxis dataKey="date" stroke="#94a3b8" style={{ fontSize: '12px' }} />
        <YAxis stroke="#94a3b8" style={{ fontSize: '12px' }} domain={['auto', 'auto']} />
        <Tooltip contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #334155', borderRadius: '8px' }} labelStyle={{ color: '#f1f5f9' }} formatter={(v: any) => [`$${Number(v).toFixed(2)}`, 'Equity']} />
        <ReferenceLine y={initialCapital} stroke="#94a3b8" strokeDasharray="3 3" />
        <Area type="monotone" dataKey="equity" stroke="#2563eb" strokeWidth={2} fill="url(#equityGradient)" />
      </AreaChart>
    </ResponsiveContainer>
  );
}
