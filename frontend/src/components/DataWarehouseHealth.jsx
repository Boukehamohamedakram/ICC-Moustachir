import React from 'react';
import { Database, CheckCircle, AlertTriangle, RefreshCw, TrendingUp, BarChart3, Clock } from 'lucide-react';

/**
 * Data Warehouse Health Dashboard
 * Shows data pipeline health, source quality, and warehouse metrics
 */
export default function DataWarehouseHealth({ healthData = [] }) {
  if (!healthData || healthData.length === 0) {
    return (
      <div style={{
        background: 'linear-gradient(135deg, rgba(59, 130, 246, 0.1) 0%, rgba(59, 130, 246, 0.05) 100%)',
        border: '1px solid rgba(59, 130, 246, 0.3)',
        borderRadius: '12px',
        padding: '2rem',
        textAlign: 'center',
        color: '#9ca3af'
      }}>
        <Database size={32} style={{ marginBottom: '1rem', opacity: 0.5 }} />
        <p>No data warehouse metrics available</p>
      </div>
    );
  }

  // Calculate overall health
  const avgHealthScore = healthData.length > 0 
    ? (healthData.reduce((acc, d) => acc + ((d.avg_rejection_rate ? (1 - d.avg_rejection_rate) * 100 : 100)), 0) / healthData.length)
    : 100;

  const getSourceName = (code) => {
    const map = {
      'marketing_campaign': 'Marketing Campaigns',
      'event': 'Event Prospecting',
      'outbound': 'Outbound CRM',
      'website': 'Website Registrations'
    };
    return map[code] || code;
  };

  const getSourceIcon = (code) => {
    const map = {
      'marketing_campaign': '📢',
      'event': '🎪',
      'outbound': '📞',
      'website': '🌐'
    };
    return map[code] || '📊';
  };

  const getHealthStatus = (rejectionRate) => {
    const quality = rejectionRate ? (1 - rejectionRate) * 100 : 100;
    if (quality > 90) return { status: 'Excellent', color: '#10b981' };
    if (quality > 75) return { status: 'Good', color: '#3b82f6' };
    if (quality > 60) return { status: 'Fair', color: '#f59e0b' };
    return { status: 'Poor', color: '#ef4444' };
  };

  const calculateDaysSinceUpdate = (lastIngestion) => {
    if (!lastIngestion) return 'Unknown';
    const lastDate = new Date(lastIngestion);
    const now = new Date();
    const diffTime = Math.abs(now - lastDate);
    const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
    return diffDays === 0 ? 'Today' : `${diffDays} days ago`;
  };

  return (
    <div style={{ marginBottom: '2rem' }}>
      {/* Section Header */}
      <div style={{ marginBottom: '1.5rem' }}>
        <h2 style={{ 
          fontSize: '1.5rem', 
          fontWeight: 700, 
          color: '#fff',
          marginBottom: '0.25rem'
        }}>Data Warehouse Health</h2>
        <p style={{ color: '#9ca3af', fontSize: '0.9rem' }}>
          Pipeline metrics, data quality, and ingestion status
        </p>
      </div>

      {/* Overall Health Score */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
        gap: '1rem',
        marginBottom: '1.5rem'
      }}>
        {/* Overall Score */}
        <div style={{
          background: 'linear-gradient(135deg, rgba(16, 185, 129, 0.1) 0%, rgba(16, 185, 129, 0.05) 100%)',
          border: '1px solid rgba(16, 185, 129, 0.3)',
          borderRadius: '12px',
          padding: '1.25rem',
          backdropFilter: 'blur(10px)',
          textAlign: 'center'
        }}>
          <div style={{ fontSize: '0.75rem', color: '#9ca3af', marginBottom: '0.5rem', textTransform: 'uppercase', letterSpacing: '0.05em', fontWeight: 600 }}>
            Overall Health
          </div>
          <div style={{ fontSize: '2.5rem', fontWeight: 700, color: '#10b981', marginBottom: '0.5rem' }}>
            {avgHealthScore.toFixed(0)}%
          </div>
          <div style={{ fontSize: '0.85rem', color: '#6b7280' }}>Data Quality Score</div>
        </div>

        {/* Active Sources */}
        <div style={{
          background: 'linear-gradient(135deg, rgba(59, 130, 246, 0.1) 0%, rgba(59, 130, 246, 0.05) 100%)',
          border: '1px solid rgba(59, 130, 246, 0.3)',
          borderRadius: '12px',
          padding: '1.25rem',
          backdropFilter: 'blur(10px)',
          textAlign: 'center'
        }}>
          <div style={{ fontSize: '0.75rem', color: '#9ca3af', marginBottom: '0.5rem', textTransform: 'uppercase', letterSpacing: '0.05em', fontWeight: 600 }}>
            Active Sources
          </div>
          <div style={{ fontSize: '2.5rem', fontWeight: 700, color: '#3b82f6', marginBottom: '0.5rem' }}>
            {healthData.length}
          </div>
          <div style={{ fontSize: '0.85rem', color: '#6b7280' }}>Data pipelines</div>
        </div>

        {/* Total Records */}
        <div style={{
          background: 'linear-gradient(135deg, rgba(139, 92, 246, 0.1) 0%, rgba(139, 92, 246, 0.05) 100%)',
          border: '1px solid rgba(139, 92, 246, 0.3)',
          borderRadius: '12px',
          padding: '1.25rem',
          backdropFilter: 'blur(10px)',
          textAlign: 'center'
        }}>
          <div style={{ fontSize: '0.75rem', color: '#9ca3af', marginBottom: '0.5rem', textTransform: 'uppercase', letterSpacing: '0.05em', fontWeight: 600 }}>
            Total Records
          </div>
          <div style={{ fontSize: '2.5rem', fontWeight: 700, color: '#8b5cf6', marginBottom: '0.5rem' }}>
            {healthData.reduce((acc, h) => acc + (h.ingestion_count || 0), 0)}
          </div>
          <div style={{ fontSize: '0.85rem', color: '#6b7280' }}>Ingestions</div>
        </div>
      </div>

      {/* Data Source Status Cards */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))',
        gap: '1rem'
      }}>
        {healthData.map((source) => {
          const quality = source.avg_rejection_rate ? (1 - source.avg_rejection_rate) * 100 : 100;
          const health = getHealthStatus(source.avg_rejection_rate);
          const daysSince = calculateDaysSinceUpdate(source.last_ingestion);

          return (
            <div
              key={source.source_type}
              style={{
                background: 'linear-gradient(135deg, rgba(31, 41, 55, 0.6) 0%, rgba(17, 24, 39, 0.6) 100%)',
                border: '1px solid rgba(75, 85, 99, 0.3)',
                borderRadius: '12px',
                padding: '1.25rem',
                backdropFilter: 'blur(10px)',
                display: 'flex',
                flexDirection: 'column',
                gap: '0.75rem',
                position: 'relative',
                overflow: 'hidden'
              }}
            >
              {/* Top accent bar */}
              <div
                style={{
                  position: 'absolute',
                  top: 0,
                  left: 0,
                  right: 0,
                  height: '2px',
                  background: health.color,
                }}
              />

              {/* Header: Source Name & Icon */}
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                <span style={{ fontSize: '1.5rem' }}>{getSourceIcon(source.source_type)}</span>
                <div style={{ flex: 1 }}>
                  <div style={{ fontSize: '0.95rem', fontWeight: 600, color: '#fff' }}>
                    {getSourceName(source.source_type)}
                  </div>
                </div>
                {quality > 90 ? (
                  <CheckCircle size={18} style={{ color: '#10b981' }} />
                ) : quality > 75 ? (
                  <RefreshCw size={18} style={{ color: '#3b82f6' }} />
                ) : (
                  <AlertTriangle size={18} style={{ color: '#f59e0b' }} />
                )}
              </div>

              {/* Quality Metrics Row */}
              <div style={{
                display: 'grid',
                gridTemplateColumns: '1fr 1fr',
                gap: '0.75rem',
                fontSize: '0.85rem',
                paddingTop: '0.5rem',
                borderTop: '1px solid rgba(75, 85, 99, 0.3)'
              }}>
                <div>
                  <div style={{ color: '#9ca3af', marginBottom: '0.25rem' }}>Quality</div>
                  <div style={{ fontSize: '1.2rem', fontWeight: 700, color: health.color }}>
                    {quality.toFixed(0)}%
                  </div>
                </div>
                <div>
                  <div style={{ color: '#9ca3af', marginBottom: '0.25rem' }}>Status</div>
                  <div style={{ fontSize: '0.9rem', fontWeight: 600, color: health.color }}>
                    {health.status}
                  </div>
                </div>
              </div>

              {/* Last Update */}
              <div style={{
                display: 'flex',
                alignItems: 'center',
                gap: '0.5rem',
                fontSize: '0.8rem',
                color: '#9ca3af',
                paddingTop: '0.5rem',
                borderTop: '1px solid rgba(75, 85, 99, 0.3)'
              }}>
                <Clock size={14} />
                <span>Last update: {daysSince}</span>
              </div>
            </div>
          );
        })}
      </div>

      {/* Data Lineage Info */}
      <div style={{
        marginTop: '1.5rem',
        background: 'linear-gradient(135deg, rgba(59, 130, 246, 0.1) 0%, rgba(59, 130, 246, 0.05) 100%)',
        border: '1px solid rgba(59, 130, 246, 0.3)',
        borderRadius: '12px',
        padding: '1rem',
        backdropFilter: 'blur(10px)',
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.5rem' }}>
          <Database size={18} style={{ color: '#3b82f6' }} />
          <h3 style={{ fontSize: '0.95rem', fontWeight: 600, color: '#fff' }}>Data Warehouse Info</h3>
        </div>
        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
          gap: '1rem',
          fontSize: '0.85rem',
          color: '#9ca3af'
        }}>
          <div>
            <span style={{ color: '#6b7280' }}>Database:</span> <span style={{ color: '#fff', fontWeight: 500 }}>PostgreSQL 15</span>
          </div>
          <div>
            <span style={{ color: '#6b7280' }}>Storage:</span> <span style={{ color: '#fff', fontWeight: 500 }}>Optimized Tables + Views</span>
          </div>
          <div>
            <span style={{ color: '#6b7280' }}>Partitions:</span> <span style={{ color: '#fff', fontWeight: 500 }}>By Year (2024-2027)</span>
          </div>
          <div>
            <span style={{ color: '#6b7280' }}>Refresh Rate:</span> <span style={{ color: '#fff', fontWeight: 500 }}>Real-time</span>
          </div>
        </div>
      </div>
    </div>
  );
}
