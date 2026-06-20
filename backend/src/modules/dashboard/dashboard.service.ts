import { prisma } from '../../shared/prisma';
import { KpiService } from '../kpi/kpi.service';

export class DashboardService {
  private static getWeekLabel(d: Date): string {
    const date = new Date(d.getTime());
    const day = date.getDay();
    const diff = date.getDate() - day + (day === 0 ? -6 : 1);
    const monday = new Date(date.setDate(diff));
    return monday.toISOString().split('T')[0];
  }

  // ==============================================================
  // EXECUTIVE DASHBOARD
  // ==============================================================
  static async getExecutiveDashboard(from: Date, to: Date) {
    // 1. KPIs
    const kpis = await KpiService.getExecutiveKpis(from, to);

    // 2. Acquisition de leads par canal (AreaChart stacked weekly)
    const leads = await prisma.factLead.findMany({
      where: { leadDate: { gte: from, lte: to } },
      include: { sourceSystem: true },
    });

    const weeklyMap: Record<string, Record<string, number>> = {};
    // Seed weeks
    let curr = new Date(from.getTime());
    while (curr <= to) {
      const wk = this.getWeekLabel(curr);
      weeklyMap[wk] = { marketing_campaign: 0, event: 0, outbound: 0, website: 0 };
      curr.setDate(curr.getDate() + 7);
    }

    leads.forEach((l) => {
      const wk = this.getWeekLabel(l.leadDate);
      const code = l.sourceSystem.code;
      if (weeklyMap[wk]) {
        if (weeklyMap[wk][code] !== undefined) {
          weeklyMap[wk][code]++;
        } else {
          weeklyMap[wk][code] = 1;
        }
      }
    });

    const acquisitionTimeline = Object.entries(weeklyMap).map(([week, channels]) => ({
      week,
      ...channels,
    })).sort((a, b) => a.week.localeCompare(b.week));

    // 3. Répartition des services (DonutChart)
    const serviceDemand = await prisma.factLead.groupBy({
      by: ['serviceId'],
      where: { leadDate: { gte: from, lte: to } },
      _count: { id: true },
    });
    const dbServices = await prisma.dimService.findMany();
    const totalLeads = serviceDemand.reduce((acc, g) => acc + g._count.id, 0);

    const serviceDemandDistribution = serviceDemand.map((g) => {
      const s = dbServices.find((sv) => sv.id === g.serviceId);
      return {
        name: s?.name || 'Inconnu',
        value: g._count.id,
        pct: totalLeads > 0 ? Math.round((g._count.id / totalLeads) * 100) : 0,
      };
    });

    // 4. Entonnoir de conversion (FunnelChart)
    // Stages: Leads -> Contactés -> Qualifiés -> Propositions -> Gagnés
    const isOppAvail = await KpiService.isOpportunityAvailable();
    let funnelData = [
      { stage: 'Leads', count: totalLeads, pct: 100 },
      { stage: 'Contactés', count: 0, pct: 0 },
      { stage: 'Qualifiés', count: 0, pct: 0 },
      { stage: 'Propositions', count: 0, pct: 0 },
      { stage: 'Gagnés', count: 0, pct: 0 },
    ];

    if (isOppAvail) {
      const oppStages = await prisma.factOpportunity.findMany({
        where: { isPlaceholder: false },
        select: { toStatus: true },
      });

      const counts = {
        contacted: oppStages.filter((o) => o.toStatus === 'contacted').length,
        qualified: oppStages.filter((o) => o.toStatus === 'qualified').length,
        proposal: oppStages.filter((o) => o.toStatus === 'proposal').length,
        won: oppStages.filter((o) => o.toStatus === 'won').length,
      };

      funnelData = [
        { stage: 'Leads', count: totalLeads, pct: 100 },
        { stage: 'Contactés', count: counts.contacted, pct: totalLeads > 0 ? Math.round((counts.contacted / totalLeads) * 100) : 0 },
        { stage: 'Qualifiés', count: counts.qualified, pct: counts.contacted > 0 ? Math.round((counts.qualified / counts.contacted) * 100) : 0 },
        { stage: 'Propositions', count: counts.proposal, pct: counts.qualified > 0 ? Math.round((counts.proposal / counts.qualified) * 100) : 0 },
        { stage: 'Gagnés', count: counts.won, pct: counts.proposal > 0 ? Math.round((counts.won / counts.proposal) * 100) : 0 },
      ];
    }

    // 5. Santé des données par source (DataTable)
    const sourceSystems = await prisma.dimSourceSystem.findMany({
      include: {
        batches: {
          orderBy: { createdAt: 'desc' },
          take: 1,
        },
      },
    });

    const dataHealthTable = sourceSystems.map((ss) => {
      const lastBatch = ss.batches[0];
      const raw = lastBatch?.rowCountRaw || 0;
      const rej = lastBatch?.rowCountRejected || 0;
      const dup = lastBatch?.rowCountDuplicate || 0;

      return {
        source: ss.name,
        lastUpdate: lastBatch?.completedAt ? lastBatch.completedAt.toISOString() : null,
        rowsCount: raw,
        rejectionRate: raw > 0 ? Math.round((rej / raw) * 1000) / 10 : 0,
        duplicateRate: raw > 0 ? Math.round((dup / raw) * 1000) / 10 : 0,
        status: lastBatch?.status || 'no_data',
      };
    });

    return {
      kpis,
      charts: {
        acquisitionTimeline,
        serviceDemandDistribution,
        funnelData,
        dataHealthTable,
      },
    };
  }

  // ==============================================================
  // COMMERCIAL DASHBOARD
  // ==============================================================
  static async getCommercialDashboard(from: Date, to: Date, employeeId?: string) {
    const kpis = await KpiService.getCommercialKpis(from, to, employeeId);

    // Timeline of activity per salesman (weekly LineChart)
    const leads = await prisma.factLead.findMany({
      where: { leadDate: { gte: from, lte: to }, employeeId: { not: null } },
      include: { employee: true },
    });

    const weekMap: Record<string, Record<string, number>> = {};
    const salesmen = Array.from(new Set(leads.map((l) => l.employee?.canonicalName).filter(Boolean)));

    let curr = new Date(from.getTime());
    while (curr <= to) {
      const wk = this.getWeekLabel(curr);
      weekMap[wk] = {};
      salesmen.forEach((sm) => {
        weekMap[wk][sm!] = 0;
      });
      curr.setDate(curr.getDate() + 7);
    }

    leads.forEach((l) => {
      const wk = this.getWeekLabel(l.leadDate);
      const name = l.employee?.canonicalName;
      if (name && weekMap[wk] && weekMap[wk][name] !== undefined) {
        weekMap[wk][name]++;
      }
    });

    const activityTimeline = Object.entries(weekMap).map(([week, counts]) => ({
      week,
      ...counts,
    })).sort((a, b) => a.week.localeCompare(b.week));

    // Unassigned Leads List (DataTable)
    const unassignedLeads = await prisma.factLead.findMany({
      where: { hasSalesman: false, leadDate: { gte: from, lte: to } },
      include: { customer: true, service: true },
      orderBy: { leadDate: 'desc' },
      take: 50,
    });

    const unassignedLeadsList = unassignedLeads.map((l) => ({
      id: l.id,
      name: l.customer?.fullName || 'Inconnu',
      email: l.customer?.email || 'N/A',
      phone: l.customer?.phoneNormalized || l.customer?.phoneRaw || 'N/A',
      service: l.service?.name || 'Inconnu',
      sector: l.sectorCode || 'N/A',
      date: l.leadDate.toISOString(),
    }));

    return {
      kpis,
      charts: {
        activityTimeline,
        unassignedLeadsList,
      },
    };
  }

  // ==============================================================
  // MARKETING DASHBOARD
  // ==============================================================
  static async getMarketingDashboard(from: Date, to: Date) {
    const kpis = await KpiService.getMarketingKpis(from, to);

    // Hourly lead volume mapping (for custom Heatmap 24h x 7d)
    const marketingLeads = await prisma.factLead.findMany({
      where: {
        sourceSystem: { code: 'marketing_campaign' },
        leadDate: { gte: from, lte: to },
      },
      select: { leadDate: true },
    });

    // We represent this as an array of objects: { hour: number, day: number, count: number }
    // day: 0=Sun, 1=Mon, ..., 6=Sat
    const heatmapData: Array<{ hour: number; day: number; count: number }> = [];
    for (let day = 0; day < 7; day++) {
      for (let hour = 0; hour < 24; hour++) {
        heatmapData.push({ hour, day, count: 0 });
      }
    }

    marketingLeads.forEach((l) => {
      const h = l.leadDate.getUTCHours();
      const d = l.leadDate.getUTCDay();
      const cell = heatmapData.find((c) => c.hour === h && c.day === d);
      if (cell) {
        cell.count++;
      }
    });

    // Geographic distribution (dim_customer.countryCode)
    const geoGroup = await prisma.dimCustomer.groupBy({
      by: ['countryCode'],
      where: { createdAt: { lte: to }, countryCode: { not: null } },
      _count: { id: true },
    });

    const geoDistribution = geoGroup.map((g) => ({
      country: g.countryCode || 'DZ',
      count: g._count.id,
    })).sort((a, b) => b.count - a.count);

    return {
      kpis,
      charts: {
        heatmapData,
        geoDistribution,
      },
    };
  }

  // ==============================================================
  // FINANCE DASHBOARD
  // ==============================================================
  static async getFinanceDashboard(from: Date, to: Date) {
    return await KpiService.getFinanceKpis(from, to);
  }

  // ==============================================================
  // PROJECT DASHBOARD
  // ==============================================================
  static async getProjectDashboard(from: Date, to: Date) {
    return await KpiService.getProjectKpis(from, to);
  }

  // ==============================================================
  // EVENT DASHBOARD
  // ==============================================================
  static async getEventDashboard(from: Date, to: Date) {
    const kpis = await KpiService.getEventKpis(from, to);

    // Event service demands
    const services = await prisma.dimService.findMany();
    const eventLeadsGroup = await prisma.factLead.groupBy({
      by: ['serviceId'],
      where: { sourceSystem: { code: 'event' }, leadDate: { gte: from, lte: to } },
      _count: { id: true },
    });

    const serviceDemandEvent = eventLeadsGroup.map((g) => {
      const s = services.find((sv) => sv.id === g.serviceId);
      return {
        service: s?.name || 'Inconnu',
        count: g._count.id,
      };
    });

    // Cross-channel prospects table (event attendees appearing in other systems)
    const mcEventParts = await prisma.factEventParticipation.findMany({
      where: {
        createdAt: { gte: from, lte: to },
        customer: { multiChannel: true },
      },
      include: { customer: true, event: true },
      orderBy: { createdAt: 'desc' },
      take: 50,
    });

    const crossChannelTable = mcEventParts.map((p) => {
      let channels: string[] = [];
      try {
        channels = Object.keys(
          typeof p.customer?.channelFlags === 'string'
            ? JSON.parse(p.customer.channelFlags)
            : p.customer?.channelFlags || {}
        );
      } catch (e) {
        channels = [p.customer?.firstSource || 'event'];
      }
      return {
        id: p.id,
        name: p.customer?.fullName || 'Prospect',
        email: p.customer?.email || 'N/A',
        channels,
        salonDate: p.event.startDate ? p.event.startDate.toISOString() : p.createdAt.toISOString(),
        otherDate: p.customer?.firstSeenAt.toISOString(),
      };
    });

    // Field completion metrics (for Row 4 progress gauges)
    const totalParts = await prisma.factEventParticipation.count({
      where: { createdAt: { gte: from, lte: to } },
    });

    const nameProvided = await prisma.factEventParticipation.count({
      where: { createdAt: { gte: from, lte: to }, projectNameProvided: true },
    });

    const stageProvided = await prisma.factEventParticipation.count({
      where: { createdAt: { gte: from, lte: to }, projectStage: { not: 'unknown' } },
    });

    const customerWithValidEmail = await prisma.factEventParticipation.count({
      where: {
        createdAt: { gte: from, lte: to },
        customer: { emailValid: true },
      },
    });

    const fieldQualityGauges = {
      totalForms: totalParts,
      projectNamePct: totalParts > 0 ? Math.round((nameProvided / totalParts) * 100) : 0,
      projectNameCount: nameProvided,
      projectStagePct: totalParts > 0 ? Math.round((stageProvided / totalParts) * 100) : 0,
      projectStageCount: stageProvided,
      emailValidPct: totalParts > 0 ? Math.round((customerWithValidEmail / totalParts) * 100) : 0,
      emailValidCount: customerWithValidEmail,
    };

    return {
      kpis,
      charts: {
        serviceDemandEvent,
        crossChannelTable,
        fieldQualityGauges,
      },
    };
  }
}
