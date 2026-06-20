export const SEGMENTS = [
  'agent_commercial',
  'service',
  'canal',
  'campagne'
];

export const KPI_CATALOG: Record<string, any> = {
  // Agent Commercial: sales & pipeline
  agent_commercial: {
    description: 'KPIs related to sales force performance and pipeline',
    kpis: [
      'leads_handled_total', 'leads_this_month', 'unassigned_count',
      'sales_conversion_pct', 'avg_sales_cycle_days', 'qualified_meetings',
      'leadsPerSalesman', 'assignmentRate', 'winRateByEmployee'
    ]
  },

  // Service: revenue, margin, product performance
  service: {
    description: 'KPIs grouped by offered services',
    kpis: [
      'total_revenue_dzd', 'total_cost_dzd', 'total_sales_revenue_dzd',
      'margin_by_service', 'ltv_dzd', 'ttm', 'revenueByService', 'marginByService'
    ]
  },

  // Canal: acquisition channels and multi-channel behaviour
  canal: {
    description: 'Acquisition channels, share and multi-channel signals',
    kpis: [
      'multichannel_count', 'multichannel_pct', 'top_channel_name',
      'leads_by_channel', 'campaignLeadTimeline'
    ]
  },

  // Campagne: marketing campaigns, CAC, ROI
  campagne: {
    description: 'Marketing campaign performance and efficiency metrics',
    kpis: [
      'marketing_spend_dzd', 'cac_dzd', 'conversion_rate_pct',
      'campaign_daily_volume', 'campaignROI'
    ]
  },

  // Cross-cutting (definitions required by executive overview)
  executive: {
    description: 'Executive-level composite KPIs and health scores',
    kpis: [
      'data_quality_score', 'pipeline_total', 'pipeline_won',
      'revenue_growth_pct', 'churn_rate_pct', 'rfm_score', 'customer_health_score'
    ]
  }
};

export default KPI_CATALOG;
