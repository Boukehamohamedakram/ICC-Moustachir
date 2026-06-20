export interface TransformedCampaignPerformance {
  rowNumber: number;
  campaignName: string;
  platform: string;
  objective: string;
  budgetDzd: number;
  date: Date;
  impressions: number;
  clicks: number;
  leadsCount: number;
  costDzd: number;
  cpl: number | null;
  ctr: number | null;
  conversionRate: number | null;
  errors: Array<{
    row: number;
    field: string;
    issue: string;
    rawValue: any;
    action: string;
  }>;
}

export class CampaignsTransformer {
  static transform(row: Record<string, any>, rowNumber: number): TransformedCampaignPerformance {
    const errors: TransformedCampaignPerformance['errors'] = [];

    const campaignName = row['campaign_name'] ? String(row['campaign_name']).trim() : 'Unknown Campaign';
    const platform = row['platform'] ? String(row['platform']).trim().toLowerCase() : 'meta';
    const objective = row['objective'] ? String(row['objective']).trim().toLowerCase() : 'lead_gen';

    let budgetDzd = 0;
    if (row['budget_dzd'] !== undefined && row['budget_dzd'] !== null && row['budget_dzd'] !== '') {
      budgetDzd = Number(row['budget_dzd']);
      if (isNaN(budgetDzd)) budgetDzd = 0;
    }

    let date = new Date();
    if (row['date']) {
      const d = new Date(row['date']);
      if (!isNaN(d.getTime())) {
        date = d;
      }
    }

    let impressions = 0;
    if (row['impressions'] !== undefined && row['impressions'] !== null && row['impressions'] !== '') {
      impressions = parseInt(row['impressions'], 10);
      if (isNaN(impressions)) impressions = 0;
    }

    let clicks = 0;
    if (row['clicks'] !== undefined && row['clicks'] !== null && row['clicks'] !== '') {
      clicks = parseInt(row['clicks'], 10);
      if (isNaN(clicks)) clicks = 0;
    }

    let leadsCount = 0;
    if (row['leads'] !== undefined && row['leads'] !== null && row['leads'] !== '') {
      leadsCount = parseInt(row['leads'], 10);
      if (isNaN(leadsCount)) leadsCount = 0;
    }

    let costDzd = 0;
    if (row['cost_dzd'] !== undefined && row['cost_dzd'] !== null && row['cost_dzd'] !== '') {
      costDzd = Number(row['cost_dzd']);
      if (isNaN(costDzd)) costDzd = 0;
    }

    const ctr = impressions > 0 ? clicks / impressions : null;
    const cpl = leadsCount > 0 ? costDzd / leadsCount : null;
    const conversionRate = clicks > 0 ? leadsCount / clicks : null;

    return {
      rowNumber,
      campaignName,
      platform,
      objective,
      budgetDzd,
      date,
      impressions,
      clicks,
      leadsCount,
      costDzd,
      ctr,
      cpl,
      conversionRate,
      errors,
    };
  }
}
