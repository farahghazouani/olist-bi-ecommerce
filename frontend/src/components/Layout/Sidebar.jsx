// frontend/src/components/Layout/Sidebar.jsx
export default function Sidebar() {
  return (
    <div style={{
      width: '220px',
      background: 'linear-gradient(180deg, #4f46e5 0%, #4338ca 100%)',
      color: '#fff',
      padding: '24px 16px',
      display: 'flex',
      flexDirection: 'column',
      gap: '4px',
      minHeight: '100vh',
    }}>
      <div style={{ fontSize: '20px', fontWeight: 700, marginBottom: '32px', padding: '0 8px' }}>
        📊 Olist BI
      </div>
      {[
        { label: 'Dashboard', active: true },
        { label: 'Ventes' },
        { label: 'Clients' },
        { label: 'Produits' },
        { label: 'Prévisions ML' },
      ].map((item) => (
        <div
          key={item.label}
          style={{
            padding: '10px 12px',
            borderRadius: '8px',
            background: item.active ? 'rgba(255,255,255,0.15)' : 'transparent',
            fontSize: '14px',
            fontWeight: item.active ? 600 : 400,
            cursor: 'pointer',
          }}
        >
          {item.label}
        </div>
      ))}
    </div>
  );
}