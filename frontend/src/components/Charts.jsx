import React from 'react';
import { 
  BarChart, Bar, Cell, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer,
  PieChart, Pie, AreaChart, Area
} from 'recharts';

const COLORS = ['#1A3C8F', '#00B4D8', '#8b5cf6', '#e11d48', '#10b981', '#f59e0b'];

export function TimelineChart({ data }) {
  // Pivot data for Recharts stacked bar
  // Data comes in as: [{ period, channel_name_fr, count }]
  const periods = {};
  data.forEach(item => {
    const p = item.period;
    if (!periods[p]) periods[p] = { name: p };
    periods[p][item.channel_name_fr] = item.count;
  });
  const chartData = Object.values(periods).sort((a,b) => new Date(a.name) - new Date(b.name));

  const channels = [...new Set(data.map(item => item.channel_name_fr))];

  return (
    <div style={{ width: '100%', height: 350 }}>
      <ResponsiveContainer>
        <BarChart data={chartData} margin={{ top: 20, right: 30, left: 20, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
          <XAxis dataKey="name" stroke="#94a3b8" />
          <YAxis stroke="#94a3b8" />
          <Tooltip contentStyle={{ backgroundColor: '#0e172a', borderColor: 'rgba(255,255,255,0.1)', color: '#fff' }} />
          <Legend />
          {channels.map((chan, idx) => (
            <Bar key={chan} dataKey={chan} stackId="a" fill={COLORS[idx % COLORS.length]} />
          ))}
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

export function ServicePieChart({ data }) {
  // Aggregate data by service
  const serviceCounts = {};
  data.forEach(item => {
    const s = item.service_name_fr;
    serviceCounts[s] = (serviceCounts[s] || 0) + item.lead_count;
  });
  const chartData = Object.keys(serviceCounts).map(k => ({
    name: k,
    value: serviceCounts[k]
  }));

  return (
    <div style={{ width: '100%', height: 300, display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
      <ResponsiveContainer width="100%" height={260}>
        <PieChart>
          <Pie
            data={chartData}
            cx="50%"
            cy="50%"
            innerRadius={60}
            outerRadius={90}
            paddingAngle={5}
            dataKey="value"
          >
            {chartData.map((entry, index) => (
              <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
            ))}
          </Pie>
          <Tooltip contentStyle={{ backgroundColor: '#0e172a', borderColor: 'rgba(255,255,255,0.1)', color: '#fff' }} />
        </PieChart>
      </ResponsiveContainer>
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.75rem', justifyContent: 'center', marginTop: '-10px' }}>
        {chartData.map((item, idx) => (
          <div key={item.name} style={{ display: 'flex', alignItems: 'center', gap: '0.25rem', fontSize: '0.75rem', color: '#94a3b8' }}>
            <span style={{ width: 10, height: 10, borderRadius: '50%', backgroundColor: COLORS[idx % COLORS.length] }}></span>
            <span>{item.name} ({item.value})</span>
          </div>
        ))}
      </div>
    </div>
  );
}

export function ServiceChannelMatrix({ data }) {
  const services = [...new Set(data.map(item => item.service_name_fr))];
  const channels = [...new Set(data.map(item => item.channel_name_fr))];

  // Map to 2D
  const matrix = {};
  services.forEach(s => {
    matrix[s] = {};
    channels.forEach(c => {
      matrix[s][c] = 0;
    });
  });

  data.forEach(item => {
    if (matrix[item.service_name_fr]) {
      matrix[item.service_name_fr][item.channel_name_fr] = item.lead_count;
    }
  });

  return (
    <div className="table-container">
      <table className="data-table" style={{ fontSize: '0.85rem' }}>
        <thead>
          <tr>
            <th>Service</th>
            {channels.map(c => (
              <th key={c}>{c}</th>
            ))}
            <th style={{ fontWeight: 'bold' }}>Total</th>
          </tr>
        </thead>
        <tbody>
          {services.map(s => {
            let rowTotal = 0;
            return (
              <tr key={s}>
                <td style={{ fontWeight: '500', color: '#fff' }}>{s}</td>
                {channels.map(c => {
                  const val = matrix[s][c] || 0;
                  rowTotal += val;
                  return <td key={c}>{val}</td>;
                })}
                <td style={{ fontWeight: 'bold', color: 'var(--accent)' }}>{rowTotal}</td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}

export function SalesmanPerformanceChart({ data }) {
  // Aggregate leads handled by salesman
  const salesmenMap = {};
  data.forEach(item => {
    const name = item.salesman_name;
    salesmenMap[name] = (salesmenMap[name] || 0) + item.leads_handled;
  });
  
  const chartData = Object.keys(salesmenMap).map(k => ({
    name: k,
    value: salesmenMap[k]
  })).sort((a, b) => b.value - a.value);

  return (
    <div style={{ width: '100%', height: 350 }}>
      <ResponsiveContainer>
        <BarChart data={chartData} margin={{ top: 20, right: 30, left: 20, bottom: 40 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
          <XAxis 
            dataKey="name" 
            stroke="#94a3b8" 
            angle={-30} 
            textAnchor="end"
            interval={0}
            height={60}
          />
          <YAxis stroke="#94a3b8" />
          <Tooltip contentStyle={{ backgroundColor: '#0e172a', borderColor: 'rgba(255,255,255,0.1)', color: '#fff' }} />
          <Bar dataKey="value" name="Leads gérés">
            {chartData.map((entry, index) => (
              <Cell 
                key={`cell-${index}`} 
                fill={entry.name === 'Unassigned' ? '#ef4444' : '#1A3C8F'} 
              />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

export function EventStageQualificationChart({ data }) {
  // Stages sorted by priority
  // data: [{ stage_name_fr, stage_code, priority_score, prospect_count, pct }]
  const sortedData = [...data].sort((a,b) => b.priority_score - a.priority_score);

  const STAGE_COLORS = {
    'idea_only': '#64748b',        // grey
    'founding': '#eab308',         // yellow
    'existing': '#22c55e',         // green
    'seeking_funding': '#3b82f6'   // blue
  };

  return (
    <div style={{ width: '100%', height: 260 }}>
      <ResponsiveContainer>
        <BarChart
          layout="vertical"
          data={sortedData}
          margin={{ top: 20, right: 30, left: 10, bottom: 5 }}
        >
          <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
          <XAxis type="number" stroke="#94a3b8" />
          <YAxis dataKey="stage_name_fr" type="category" stroke="#94a3b8" width={140} style={{ fontSize: '0.8rem' }} />
          <Tooltip contentStyle={{ backgroundColor: '#0e172a', borderColor: 'rgba(255,255,255,0.1)', color: '#fff' }} />
          <Bar dataKey="prospect_count" name="Nombre de prospects">
            {sortedData.map((entry, index) => (
              <Cell 
                key={`cell-${index}`} 
                fill={STAGE_COLORS[entry.stage_code] || '#1A3C8F'} 
              />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

export function WorkshopRegistrationsChart({ data }) {
  return (
    <div style={{ width: '100%', height: 300 }}>
      <ResponsiveContainer width="100%" height="100%">
        <BarChart
          data={data}
          margin={{ top: 20, right: 30, left: 20, bottom: 5 }}
        >
          <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
          <XAxis dataKey="workshop_name_fr" stroke="#94a3b8" style={{ fontSize: '0.75rem' }} />
          <YAxis stroke="#94a3b8" />
          <Tooltip contentStyle={{ backgroundColor: '#0e172a', borderColor: 'rgba(255,255,255,0.1)', color: '#fff' }} />
          <Legend />
          <Bar dataKey="registrations" name="Inscriptions totales" fill="#1A3C8F" />
          <Bar dataKey="unique_registrants" name="Inscrits uniques" fill="#00B4D8" />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
