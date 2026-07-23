// frontend/src/pages/DashboardPage.jsx
import { useEffect, useState } from 'react';
import {
  getKpiSummary,
  getRevenueByMonth,
  getTopCategories,
  getForecast,
  getClassification,
} from '../services/api';
import Sidebar from '../components/Layout/Sidebar';
import KpiCard from '../components/Dashboard/KpiCard';
import RevenueChart from '../components/Dashboard/RevenueChart';
import TopCategoriesChart from '../components/Dashboard/TopCategoriesChart';
import MlInsightsCard from '../components/Dashboard/MlInsightsCard';
import ChatWidget from '../components/Chatbot/ChatWidget';

export default function DashboardPage() {
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    Promise.all([
      getKpiSummary(),
      getRevenueByMonth(),
      getTopCategories(5),
      getForecast(),
      getClassification(),
    ])
      .then(([summary, revenue, categories, forecast, classification]) => {
        setData({ summary, revenue, categories, forecast, classification });
      })
      .catch(() =>
        setError('Impossible de charger les données. Le backend est-il démarré ?')
      );
  }, []);

  if (error) return <p style={{ color: 'red', padding: 32 }}>{error}</p>;
  if (!data) return <p style={{ padding: 32 }}>Chargement...</p>;

  return (
    <div
      style={{
        display: 'flex',
        background: '#f3f4f6',
        minHeight: '100vh',
        fontFamily: 'system-ui, sans-serif',
      }}
    >
      <Sidebar />

      <div
        style={{
          flex: 1,
          padding: '32px',
          display: 'grid',
          gridTemplateColumns: '2fr 1fr',
          gap: '24px',
          alignItems: 'start',
        }}
      >
        <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
          <h1 style={{ margin: 0, fontSize: '24px' }}>Dashboard Olist BI</h1>

          <div style={{ display: 'flex', gap: '16px' }}>
            <KpiCard
              label="Chiffre d'affaires total"
              value={data.summary.total_revenue.toLocaleString('fr-FR', {
                minimumFractionDigits: 2,
              })}
              suffix=" R$"
              accentColor="#6366f1"
              icon="💰"
            />
            <KpiCard
              label="Commandes"
              value={data.summary.total_orders.toLocaleString('fr-FR')}
              accentColor="#22c55e"
              icon="📦"
            />
            <KpiCard
              label="Panier moyen"
              value={data.summary.avg_order_value.toFixed(2)}
              suffix=" R$"
              accentColor="#f59e0b"
              icon="🛒"
            />
          </div>

          <RevenueChart data={data.revenue} />

          <MlInsightsCard
            forecast={data.forecast}
            classification={data.classification}
          />

          <TopCategoriesChart data={data.categories} />
        </div>

        <ChatWidget />
      </div>
    </div>
  );
}