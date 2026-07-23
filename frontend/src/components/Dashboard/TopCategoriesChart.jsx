// frontend/src/components/Dashboard/TopCategoriesChart.jsx
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts';

const COLORS = ['#6366f1', '#818cf8', '#a5b4fc', '#c7d2fe', '#e0e7ff'];

export default function TopCategoriesChart({ data }) {
  return (
    <div style={{ background: '#fff', borderRadius: '14px', padding: '20px 24px', boxShadow: '0 1px 3px rgba(0,0,0,0.08)' }}>
      <h3 style={{ marginTop: 0, marginBottom: '16px', color: '#111827', fontSize: '15px' }}>
        Top 5 catégories par CA
      </h3>
      <ResponsiveContainer width="100%" height={220}>
        <BarChart data={data} layout="vertical" margin={{ left: 10 }}>
          <XAxis type="number" tick={{ fontSize: 11 }} />
          <YAxis dataKey="category" type="category" width={110} tick={{ fontSize: 11 }} />
          <Tooltip formatter={(v) => `${v.toLocaleString('fr-FR', { minimumFractionDigits: 2 })} R$`} />
          <Bar dataKey="revenue" radius={[0, 6, 6, 0]}>
            {data.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}