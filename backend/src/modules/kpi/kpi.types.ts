export interface KpiResponse {
  value: number | null;
  trend: number | null;
  unit: string;
  dataAvailable: boolean;
  lastUpdated: string;
}

export interface KpisExecutive {
  totalUniqueProspects: KpiResponse;
  leadsThisPeriod: KpiResponse;
  multiChannelRate: KpiResponse;
  dataHealthScore: KpiResponse;
  totalRevenue: KpiResponse;
  grossMarginPct: KpiResponse;
  conversionRate: KpiResponse;
  avgDealValue: KpiResponse;
}

export interface KpisCommercial {
  leadsPerSalesman: Array<{
    salesmanName: string;
    leadCount: number;
    serviceBreakdown: Array<{ serviceCode: string; count: number }>;
    assignmentRate: number;
  }>;
  unassignedLeadsCount: KpiResponse;
  assignmentRate: KpiResponse;
  b2bSectorDistribution: Array<{
    sectorCode: string;
    sectorName: string;
    leadCount: number;
    pct: number;
  }>;
  salesCycleAvgDays: KpiResponse;
  winRateByEmployee: Array<{
    salesmanName: string;
    winRate: number;
    dealCount: number;
  }>;
}

export interface KpisMarketing {
  leadsByChannel: Array<{ channelCode: string; channelName: string; count: number; pct: number }>;
  serviceDemandDistribution: Array<{ serviceCode: string; serviceName: string; count: number; pct: number }>;
  campaignLeadTimeline: Array<{ date: string; count: number }>;
  workshopRegistrations: Array<{ workshopCode: string; rawCount: number; uniqueCount: number; dupCount: number }>;
  multiChannelProspects: Array<{
    customerId: string;
    fullName: string;
    email: string;
    channels: string[];
    firstSeenAt: string;
  }>;
  cac: KpiResponse;
  campaignROI: KpiResponse;
}

export interface KpisFinance {
  revenueByService: Array<{ serviceCode: string; serviceName: string; revenue: number }>;
  marginByService: Array<{ serviceCode: string; serviceName: string; margin: number; marginPct: number }>;
  avgTransactionValue: KpiResponse;
  accountsReceivableDays: KpiResponse;
  collectionRate: KpiResponse;
  ltv: KpiResponse;
  cac: KpiResponse;
  ltvCacRatio: KpiResponse;
  overdueInvoicesCount: KpiResponse;
  overdueAmountDzd: KpiResponse;
  monthlyRevenueTrend: Array<{ month: string; revenue: number; margin: number }>;
}

export interface KpisProject {
  onTimeDeliveryRate: KpiResponse;
  avgDelayDays: KpiResponse;
  avgSatisfactionScore: KpiResponse;
  projectThroughput: KpiResponse;
  activeProjectsCount: KpiResponse;
  backlogSize: KpiResponse;
  completionRateByService: Array<{ serviceCode: string; serviceName: string; rate: number }>;
}

export interface KpisEvent {
  totalEventLeads: KpiResponse;
  qualificationRate: KpiResponse;
  stageDistribution: Array<{ stage: string; count: number; pct: number; priorityScore: number }>;
  highPriorityProspects: Array<{
    customerId: string;
    fullName: string;
    email: string;
    stage: string;
    recommendedService: string;
    lastSeenAt: string;
  }>;
  eventCrossChannelRate: KpiResponse;
  postEventConversionRate: KpiResponse;
}
