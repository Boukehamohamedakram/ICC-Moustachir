import React from 'react';
import { Lock, Info, ArrowUpRight, ArrowDownRight } from 'lucide-react';

export default function MetricCard({ 
  title, 
  value, 
  subtitle, 
  icon: Icon, 
  isLocked = false, 
  tooltip = "", 
  trend = null, 
  trendType = "up" 
}) {
  if (isLocked) {
    return (
      <div className="card card-locked glass glow-hover">
        <div className="lock-badge">
          <Lock size={12} />
          <span>Verrouillé</span>
        </div>
        <div className="card-title">
          {Icon && <Icon size={20} className="text-muted" />}
          <span>{title}</span>
        </div>
        <div className="metric-value">Pending</div>
        <div className="metric-footer">
          <Info size={14} />
          <span>En attente de données ({tooltip})</span>
        </div>
      </div>
    );
  }

  return (
    <div className="card glass glow-hover">
      <div className="card-title" style={{ justifyContent: 'space-between' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          {Icon && <Icon size={20} style={{ color: 'var(--accent)' }} />}
          <span>{title}</span>
        </div>
        {tooltip && (
          <div title={tooltip} style={{ cursor: 'help', color: 'var(--text-muted)' }}>
            <Info size={14} />
          </div>
        )}
      </div>
      
      <div className="metric-value">{value}</div>
      
      {subtitle && (
        <div className="card-subtitle">{subtitle}</div>
      )}

      {trend && (
        <div className="metric-footer">
          {trendType === 'up' ? (
            <span className="metric-trend-up" style={{ display: 'flex', alignItems: 'center' }}>
              <ArrowUpRight size={16} /> {trend}
            </span>
          ) : (
            <span className="metric-trend-down" style={{ display: 'flex', alignItems: 'center' }}>
              <ArrowDownRight size={16} /> {trend}
            </span>
          )}
          <span style={{ color: 'var(--text-muted)', marginLeft: '4px' }}>par rapport au mois dernier</span>
        </div>
      )}
    </div>
  );
}
