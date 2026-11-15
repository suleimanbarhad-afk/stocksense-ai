import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, Cell } from 'recharts';

interface Props { data: { name: string; value: number }[]; height?: number; }

export function MetricBarChart({ data, height = 300 }: Props) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <BarChart data={data} layout="vertical">
        <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
        <XAxis type="number" stroke="#94a3b8" style={{ fontSize: '12px' }} />
        <YAxis dataKey="name" type="category" stroke="#94a3b8" style={{ fontSize: '12px' }} width={140} />
        <Tooltip contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #334155', borderRadius: '8px' }} labelStyle={{ color: '#f1f5f9' }} />
        <Bar dataKey="value" radius={[0, 4, 4, 0]}>
          {data.map((_, i) => <Cell key={i} fill={['#2563eb', '#3b82f6', '#60a5fa', '#93c5fd', '#dbeafe'][i % 5]} />)}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
}
