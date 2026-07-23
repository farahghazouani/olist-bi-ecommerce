// frontend/src/components/Dashboard/KpiCard.jsx
export default function KpiCard({
  label,
  value,
  suffix = '',
  accentColor = '#6366f1',
  icon,
}) {
  return (
    <div
      style={{
        background: '#fff',
        borderRadius: '14px',
        padding: '20px 24px',
        boxShadow: '0 1px 3px rgba(0,0,0,0.08)',
        flex: 1,
        borderLeft: `4px solid ${accentColor}`,
      }}
    >
      <div
        style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'flex-start',
        }}
      >
        <div>
          <p style={{ margin: 0, color: '#6b7280', fontSize: '13px' }}>
            {label}
          </p>
          <p
            style={{
              margin: '8px 0 0',
              fontSize: '26px',
              fontWeight: 700,
              color: '#111827',
            }}
          >
            {value}
            {suffix}
          </p>
        </div>
        {icon && <span style={{ fontSize: '24px' }}>{icon}</span>}
      </div>
    </div>
  );
}